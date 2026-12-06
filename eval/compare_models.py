"""Compare coach models on the same processed match (Gemma 4 vs Qwen3 and so on).

Run from the repo root with the API venv active, once per model, with that
model's llama-server listening on RR_LLM_BASE_URL:

    # 1. Qwen3-14B (the 26 Sep baseline)
    RR_LLM_MODEL=qwen3-14b-q4_k_m python -m eval.compare_models run \\
        --match-id match-abc123 --label qwen3-14b --langs en,pl,nl

    # 2. Restart llama-server with Gemma 4 12B, then
    RR_LLM_MODEL=gemma-4-12b-it-q6_k python -m eval.compare_models run \\
        --match-id match-abc123 --label gemma-4-12b --langs en,pl,nl

    # 3. Side-by-side table plus every text, for a native read of PL and NL
    python -m eval.compare_models report eval/results/qwen3-14b.json eval/results/gemma-4-12b.json

    # The no-model row (code ranker and finding templates), no llama-server needed
    python -m eval.compare_models run --match-id match-abc123 --label no-model --baseline

    # Blind read: an anonymised sheet per rater, then the scores per model
    python -m eval.compare_models blind eval/results/*.json --out-dir eval/results
    python -m eval.compare_models ratings blind-pawel.csv blind-aleks.csv --key eval/results/blind-key.json

``report`` and ``blind`` take any number of run files and merge runs with the same
label (one per match). ``eval/run_comparison.py`` runs every model in
``eval/models.json`` on every analysed match and calls both.

Each run does what the app does for one player: moment selection (thinking
on), an explanation per moment and language, and a few Ask questions. The
match's stored moments and their stored explanations are put back after
selection and new explanations are not stored, so the app's data is unchanged
and every model explains the same moments. Sampling comes from the model name
(see ``SAMPLING_PROFILES``) unless ``--sampling`` or the RR_LLM_* overrides say
otherwise.

Everything stays local: the model is whatever llama-server serves, and no
hosted API is called (decision #16).
"""

from __future__ import annotations

import argparse
import csv
import glob
import io
import itertools
import json
import random
import re
import shutil
import statistics
import subprocess
import sys
import time
from collections import defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "api"))

RESULTS_DIR = ROOT / "eval" / "results"

# Asked about the first moment's round, the first good moment and the match
QUESTIONS = {
    "en": ["What was my biggest mistake in this round?", "What did I do well here?", "What should I work on next match?"],
    "pl": ["Jaki był mój największy błąd w tej rundzie?", "Co zrobiłem tu dobrze?", "Nad czym mam popracować w następnym meczu?"],
    "nl": ["Wat was mijn grootste fout in deze ronde?", "Wat deed ik hier goed?", "Waar moet ik de volgende match aan werken?"],
}
# Coach page questions over all the player's matches (the 1 Dec rehearsal asked the first one)
ACROSS_QUESTIONS = {
    "en": ["What did I do well in my last match?", "What is my most common mistake across my matches?",
           "Do I trade my teammates often enough?"],
    "pl": ["Co zrobiłem dobrze w ostatnim meczu?", "Jaki jest mój najczęstszy błąd we wszystkich meczach?",
           "Czy wystarczająco często robię trade za kolegów z drużyny?"],
}
HOWTO_QUESTION = {"en": "How should I play B site on Ancient as a CT?", "pl": "Jak grać B na Ancient jako CT?"}

# Every job the app gives the model, in the order of the report
KINDS = {
    "explain": "Moment explanation",
    "summary": "Review summary",
    "wrapup": "Review wrap-up",
    "round": "Any-round explanation",
    "window": "Bookmarked window",
    "ask": "Studio Ask",
    "across": "Coach page question",
    "howto": "Coach page how-to",
    "starter": "How-to, no matches yet",
    "plan": "Practice plan",
}


class CapturingTraces:
    """Keeps every trace record in memory and still writes them to the traces folder."""

    def __init__(self, inner: Any) -> None:
        self.inner = inner
        self.records: list[dict[str, Any]] = []

    def write(self, record: dict[str, Any]) -> Any:
        self.records.append(record)
        return self.inner.write(record)

    def last(self) -> dict[str, Any]:
        """The newest record since the previous call, so an answer that wrote none (a template) gets {}."""
        record = self.records[-1] if self.records else {}
        self.records.clear()
        return record


def gpu_memory_mib() -> int | None:
    """Used VRAM on the first GPU, when nvidia-smi is on PATH."""
    if not shutil.which("nvidia-smi"):
        return None
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10, check=True,
        ).stdout
        return int(out.split()[0])
    except (subprocess.SubprocessError, ValueError, IndexError):
        return None


def _tool_stats(record: dict[str, Any]) -> dict[str, int]:
    steps = [s for run in record.get("runs") or [] for s in run.get("steps") or []]
    return {"toolCalls": len(steps), "toolErrors": sum(1 for s in steps if s.get("error"))}


def _evidence(text: str, summaries: dict[str, str], ids: Sequence[str] = ()) -> list[str]:
    """The findings a rater needs to judge an answer: the moment's own, then every one it cites."""
    cited = re.findall(r"\b(?:M\d+:)?F\d+\b", text)  # [F3] in one match, [M2:F3] across matches
    return [f"{i}: {summaries[i]}" for i in dict.fromkeys([*ids, *cited]) if i in summaries]


def _other_round(findings: list[Any], moments: list[Any]) -> Any:
    """The strongest finding in a round the review left out: what a player opens by hand in Studio."""
    taken = {m.round for m in moments}
    return max((f for f in findings if f.round not in taken), key=lambda f: f.severity, default=None)


def _answer_row(kind: str, target: str, lang: str, text: str, source: str, errors: list[str], record: dict[str, Any], wall_s: float,
                about: str = "", evidence: Sequence[str] = ()) -> dict[str, Any]:
    return {
        "kind": kind,
        "target": target,
        "about": about,
        "lang": lang,
        "text": text,
        "source": source,
        "evidence": list(evidence),
        "verified": source == "agent",
        "repaired": bool(record.get("repaired")),
        "autocited": bool((record.get("verifier") or {}).get("autocited")),
        "errors": errors,
        "latencyS": round(wall_s, 2),
        "maxStepsHit": any(r.get("finish") == "max_steps" for r in record.get("runs") or []),
        **_tool_stats(record),
    }


def run(args: argparse.Namespace, llm: Any = None) -> Path:
    from app.coach.agent import TraceWriter
    from app.coach.jobs import CoachJobs, run_sync
    from app.coach.llm_client import LLMClient
    from app.coach.tools import cross_match_findings
    from app.core.config import settings
    from app.models.contracts import AskRequest, CoachAskRequest
    from app.repositories.matches import repo

    baseline = getattr(args, "baseline", False)
    # The no-model row: with the model switched off the jobs answer from the ranker and finding templates
    settings.llm_enabled = not baseline
    llm = llm or LLMClient(base_url=args.base_url, model="no-model" if baseline else args.model, sampling=args.sampling)
    if not baseline and not llm.available():
        sys.exit(f"No model server answers at {llm.base_url}. Start llama-server first.")
    record = repo.get(args.match_id)
    if record is None:
        sys.exit(f"Unknown match {args.match_id!r}. Known: {', '.join(repo.list_ids())}")
    player_id = args.player or (record.get("match") or {}).get("selectedPlayerId")
    if not player_id or not repo.analysis.has_analysis(args.match_id, player_id):
        sys.exit("Pick a player with --player (the match has no analysed player yet).")

    traces = CapturingTraces(TraceWriter(settings.resolved_traces_dir()))
    jobs = CoachJobs(repo, llm=llm, traces=traces)
    langs = [x.strip() for x in args.langs.split(",") if x.strip()]
    rows: list[dict[str, Any]] = []
    vram = [gpu_memory_mib()]

    # Moment selection, then put the stored moments back so every model explains the same ones
    findings = repo.analysis.findings(args.match_id, player_id)
    summaries = {f.id: f.summary for f in findings}
    before = repo.analysis.moments(args.match_id, player_id)
    stored_texts = [e for e in repo.analysis.explanations(args.match_id, player_id) if e.target.startswith("m")]
    t0 = time.perf_counter()
    try:
        if baseline:
            from app.analysis.ranker import rank_moments

            picked, source, errors, attempts = rank_moments(findings), "ranker", [], []
        else:
            sel = run_sync(jobs.select_moments(args.match_id, player_id))
            picked, source, errors, attempts = sel.moments, sel.source, sel.errors, traces.last().get("attempts") or []
    finally:  # even when selection crashes, so the app's review is never left with an eval model's picks
        # Also removes the model's picks when there were none, and drops every moment text, so those go back too
        repo.analysis.replace_moments(args.match_id, player_id, before)
        for explanation in stored_texts:
            repo.analysis.save_explanation(args.match_id, player_id, explanation)
    selection = {
        "verified": source == "agent",
        "source": source,
        "repaired": len(attempts) > 1,
        "errors": errors,
        "latencyS": round(time.perf_counter() - t0, 2),
        "picked": [{"round": m.round, "kind": m.kind, "findingIds": m.finding_ids} for m in picked],
    }
    vram.append(gpu_memory_mib())
    moments = repo.analysis.moments(args.match_id, player_id)
    mid, pid = args.match_id, player_id
    player_jobs = getattr(args, "player_jobs", False)
    if player_jobs:
        summaries.update({f.id: f.summary for _ref, _record, f in cross_match_findings(pid)})

    def answer(kind: str, target: str, lang: str, about: str, call: Any, ids: Sequence[str] = ()) -> None:
        """Run one app job the way its route does (nothing stored) and keep the row."""
        t0 = time.perf_counter()
        out = run_sync(call())
        text = out.answer if hasattr(out, "answer") else out.text
        errors = list(getattr(out, "errors", None) or getattr(out, "verifier_errors", None) or [])
        rows.append(_answer_row(kind, target, lang, text, out.source, errors, traces.last(), time.perf_counter() - t0,
                                about=about, evidence=_evidence(text, summaries, ids)))
        print(f"  {kind} {target if kind in ('explain', 'round', 'window') else ''} {lang}: {out.source}", flush=True)

    other = _other_round(findings, moments)
    for _ in range(args.repeat):
        for lang in langs:
            # The review: moment texts, then the summary and wrap-up (pipeline, after selection)
            for m in moments:
                answer("explain", m.id, lang, f"round {m.round}, {m.kind}",
                       lambda: jobs.explain(mid, pid, m.id, lang, store=False), m.finding_ids)
            for part in ("summary", "wrapup"):
                answer(part, part, lang, "whole review", lambda: jobs.review(mid, pid, part, lang, store=False),
                       [i for m in moments for i in m.finding_ids])
            # Studio, by hand: a round outside the review, and a bookmarked window around its key finding
            if other is not None:
                rnd = other.round
                answer("round", f"r{rnd}", lang, f"round {rnd}", lambda: jobs.explain(mid, pid, f"r{rnd}", lang, store=False),
                       [f.id for f in findings if f.round == rnd])
                window = f"w{rnd}:{max(0.0, other.t - 8):.1f}-{other.t + 4:.1f}"
                answer("window", window, lang, f"round {rnd}, {window.split(':')[1]} s",
                       lambda: jobs.explain(mid, pid, window, lang, store=False), [other.id])
            # Studio Ask about a round, a good moment and the whole match
            first = moments[0] if moments else None
            good = next((m for m in moments if m.kind == "good"), first)
            asks = [
                (f"round {first.round}" if first else "whole match",
                 AskRequest.model_validate({"question": QUESTIONS[lang][0], "language": lang, "round": first.round if first else None})),
                (f"moment {good.id}, round {good.round}" if good else "whole match",
                 AskRequest.model_validate({"question": QUESTIONS[lang][1], "language": lang, "momentId": good.id if good else None})),
                ("whole match", AskRequest.model_validate({"question": QUESTIONS[lang][2], "language": lang})),
            ]
            for about, req in asks:
                answer("ask", req.question, lang, about, lambda: jobs.ask(mid, pid, req))
            # Coach page, once per model: questions over every match, a how-to, a new user's how-to, the plan
            if player_jobs:
                for q in ACROSS_QUESTIONS[lang]:
                    answer("across", q, lang, "all matches", lambda: jobs.ask_across(pid, CoachAskRequest(question=q, language=lang)))
                howto = CoachAskRequest(question=HOWTO_QUESTION[lang], language=lang)
                answer("howto", howto.question, lang, "all matches", lambda: jobs.ask_across(pid, howto))
                answer("starter", howto.question, lang, "no matches yet", lambda: jobs.ask_across(None, howto))
                answer("plan", "practice plan", lang, "all matches", lambda: jobs.practice_plan(pid, lang))
            vram.append(gpu_memory_mib())

    result = {
        "label": args.label,
        "baseline": baseline,
        "map": (record.get("match") or {}).get("map"),
        "model": llm.model,
        "sampling": llm.sampling,
        "samplingOverrides": {k: v for k, v in llm.sampling_overrides.items() if v is not None},
        "baseUrl": llm.base_url,
        "matchId": args.match_id,
        "playerId": player_id,
        "langs": langs,
        "ranAt": datetime.now(UTC).isoformat(),
        "vramMiBPeak": max((v for v in vram if v is not None), default=None),
        "selection": selection,
        "answers": rows,
        "summary": summarise([selection], rows),
    }
    out = Path(args.out) if args.out else RESULTS_DIR / f"{args.label}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result["summary"], indent=2))
    print(f"Wrote {out}")
    return out


def summarise(selections: list[dict[str, Any]], rows: list[dict[str, Any]]) -> dict[str, Any]:
    def rate(items: list[dict[str, Any]]) -> str:
        return f"{sum(r['verified'] for r in items)}/{len(items)}"

    def median(xs: list[float]) -> float | None:
        return round(statistics.median(xs), 2) if xs else None

    calls = sum(r["toolCalls"] for r in rows)
    failed = sum(r["toolErrors"] for r in rows)
    by_kind = {k: [r for r in rows if r["kind"] == k] for k in dict.fromkeys([*KINDS, *(r["kind"] for r in rows)])}
    return {
        "selectionVerified": rate(selections),
        "selectionLatencyS": median([s["latencyS"] for s in selections]),
        "verified": rate(rows),
        "byLang": {lang: rate([r for r in rows if r["lang"] == lang]) for lang in sorted({r["lang"] for r in rows})},
        "byKind": {k: {"verified": rate(v), "medianS": median([r["latencyS"] for r in v])} for k, v in by_kind.items() if v},
        "medianS": median([r["latencyS"] for r in rows]),
        "repaired": sum(r["repaired"] for r in rows),
        "autocited": sum(r["autocited"] for r in rows),
        "maxStepsHit": sum(r["maxStepsHit"] for r in rows),
        "toolCalls": calls,
        "toolCallSuccess": f"{calls - failed}/{calls}",
    }


def _load(paths: list[str], labels: set[str] | None = None) -> list[dict[str, Any]]:
    """One entry per label, merging its runs (one per match), in the order the labels first appear."""
    runs: dict[str, list[dict[str, Any]]] = {}
    # PowerShell passes "*" through to Python, so expand patterns here
    for p in (q for p in paths for q in (sorted(glob.glob(p)) if glob.has_magic(p) else [p])):
        r = json.loads(Path(p).read_text(encoding="utf-8"))
        if labels is None or r["label"] in labels:
            runs.setdefault(r["label"], []).append(r)
    merged = []
    for group in runs.values():
        answers = [{**a, "match": r["matchId"]} for r in group for a in r["answers"]]
        merged.append({
            **group[0],
            "matches": {r["matchId"]: r.get("map") for r in group},
            "answers": answers,
            "vramMiBPeak": max((r["vramMiBPeak"] for r in group if r.get("vramMiBPeak")), default=None),
            "summary": summarise([r["selection"] for r in group], answers),
        })
    return merged


def _summary_rows(results: list[dict[str, Any]]) -> list[tuple[str, Any]]:
    def kind_cell(r: dict[str, Any], kind: str) -> str:
        b = r["summary"]["byKind"].get(kind)
        return f"{b['verified']} · {b['medianS']} s" if b else "not run"

    kinds = [k for k in dict.fromkeys(k for r in results for k in r["summary"]["byKind"])]
    return [
        ("Matches", lambda r: str(len(r["matches"]))),
        ("Moment selection passes · median time", lambda r: f"{r['summary']['selectionVerified']} · {r['summary']['selectionLatencyS']} s"),
        *((f"{KINDS.get(k, k)} passes · median time", lambda r, k=k: kind_cell(r, k)) for k in kinds),
        ("All answers passing", lambda r: r["summary"]["verified"]),
        ("  by language", lambda r: ", ".join(f"{k} {v}" for k, v in r["summary"]["byLang"].items())),
        ("Median time per answer", lambda r: f"{r['summary']['medianS']} s"),
        ("Needed a repair", lambda r: str(r["summary"]["repaired"])),
        ("Citation added by verifier", lambda r: str(r["summary"]["autocited"])),
        ("Ran out of tool steps", lambda r: str(r["summary"]["maxStepsHit"])),
        ("Tool calls without error", lambda r: r["summary"]["toolCallSuccess"]),
        ("Peak VRAM", lambda r: f"{r['vramMiBPeak'] / 1024:.1f} GB" if r.get("vramMiBPeak") else "n/a"),
        ("Sampling", lambda r: r["sampling"] + (f" {r['samplingOverrides']}" if r.get("samplingOverrides") else "")),
    ]


def report(args: argparse.Namespace) -> str:
    results = _load(args.results)
    matches = {m: mp for r in results for m, mp in r["matches"].items()}
    lines = [
        f"# Coach model comparison ({datetime.now(UTC):%d %b %Y})",
        "",
        f"{len(matches)} match(es): " + ", ".join(f"`{m}` ({mp or 'map ?'})" for m, mp in matches.items()) + ".",
        "\"Passes\" means the app's checker accepted the model's text; otherwise the app showed a template instead.",
    ]
    if any(r.get("baseline") for r in results):
        lines.append("The no-model column is the code ranker plus finding templates: grounded by construction, so pass rates do not apply.")
    lines += ["", "| | " + " | ".join(r["label"] for r in results) + " |", "|---|" + "---|" * len(results)]
    for name, cell in _summary_rows(results):
        lines.append(f"| {name} | " + " | ".join("–" if r.get("baseline") and name != "Matches" else cell(r) for r in results) + " |")
    table_end = len(lines)
    lines += ["", "## Texts", "", "Fallbacks are marked; read the Polish ones natively.", ""]
    keyed: list[defaultdict[tuple, list[dict[str, Any]]]] = []
    for r in results:  # every repeat, so a fallback in any of them is shown
        keyed.append(defaultdict(list))
        for a in r["answers"]:
            keyed[-1][(a["match"], a["kind"], a["target"], a["lang"])].append(a)
    for key in dict.fromkeys(k for d in keyed for k in d):
        match, kind, target, lang = key
        lines.append(f"### {match} · {kind} {target} ({lang})")
        lines.append("")
        for r, d in zip(results, keyed, strict=True):
            answers = d.get(key, [])
            for n, a in enumerate(answers, 1):
                if r.get("baseline"):
                    mark = " (template)"
                else:
                    mark = "" if a["verified"] else " (fallback: " + "; ".join(a["errors"][:2]) + ")"
                repeat = f" (repeat {n})" if len(answers) > 1 else ""
                lines.append(f"- **{r['label']}**{repeat}{mark}: {a['text']}")
        lines.append("")
    text = "\n".join(lines)
    out = Path(args.out) if args.out else RESULTS_DIR / "comparison.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print("\n".join(lines[:table_end]))
    print(f"Wrote {out}")
    return text


RATINGS = ("correct", "useful", "natural")
SHEET_COLUMNS = ["id", "language", "task", "about", "evidence", "answer", *RATINGS, "notes"]


def blind(args: argparse.Namespace) -> Path:
    """Rating sheet: the same sampled questions answered by every model, shuffled, labels only in the key."""
    results = _load(args.results, set(args.labels.split(",")) if getattr(args, "labels", None) else None)
    rng = random.Random(args.seed)
    groups: defaultdict[tuple[str, str], list[tuple]] = defaultdict(list)
    for key in dict.fromkeys((a["match"], a["kind"], a["target"], a["lang"]) for r in results for a in r["answers"]):
        groups[(key[1], key[3])].append(key)
    for g in groups.values():
        rng.shuffle(g)
    # Every job once before any twice, alternating the language between jobs, then the other languages
    kinds = sorted({k for k, _ in groups})
    langs = sorted({lang for _, lang in groups})
    order = [(kind, langs[(i + j) % len(langs)]) for j in range(len(langs)) for i, kind in enumerate(kinds)]
    keys = [k for batch in itertools.zip_longest(*(groups[g] for g in order if g in groups)) for k in batch if k][: args.items]
    rows = []
    for key in keys:
        for r in results:
            a = next((a for a in r["answers"] if (a["match"], a["kind"], a["target"], a["lang"]) == key), None)
            if a is not None:  # the first repeat
                rows.append((r["label"], a))
    rng.shuffle(rows)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sheet, key_path = out_dir / "blind-sheet.csv", out_dir / "blind-key.json"
    key_data: dict[str, dict[str, Any]] = {}
    table = []
    for n, (label, a) in enumerate(rows, 1):
        rid = f"B{n:03d}"
        task = a["target"] if a["kind"] in ("ask", "across", "howto", "starter") else KINDS.get(a["kind"], a["kind"])
        table.append([rid, a["lang"], task, a.get("about", ""), "\n".join(a.get("evidence") or []), a["text"], "", "", "", ""])
        key_data[rid] = {"label": label, **{k: a.get(k) for k in ("match", "kind", "target", "lang", "source", "verified")}}
    with sheet.open("w", encoding="utf-8-sig", newline="") as fh:  # BOM, so Excel shows Polish letters
        writer = csv.writer(fh)
        writer.writerow(SHEET_COLUMNS)
        writer.writerows(table)
    key_path.write_text(json.dumps(key_data, ensure_ascii=False, indent=2), encoding="utf-8")
    book = _write_xlsx(table, out_dir / "blind-sheet.xlsx")
    print(f"Wrote {sheet}{f' and {book}' if book else ''} ({len(rows)} answers to {len(keys)} questions from {len(results)} models) and {key_path}")
    return sheet


RATING_RULES = {
    "correct": "Everything the answer says matches the Evidence column. An invented cause (\"this lost you the round\") "
               "or a number that is not in the evidence makes it n.",
    "useful": "A player could act on it in their next match.",
    "natural": "It reads like a person wrote it in that language. The Polish rater judges the Polish rows.",
}
XLSX_HEADERS = ["ID", "Language", "Task", "About", "Evidence (facts from the match)", "Answer", "Correct?", "Useful?", "Natural?", "Notes"]
XLSX_WIDTHS = [7, 9, 26, 18, 48, 70, 10, 10, 10, 30]


def _write_xlsx(table: list[list[str]], path: Path) -> Path | None:
    """The rating sheet as a formatted workbook: instructions first, then rows with y/n drop-downs."""
    try:
        from openpyxl import Workbook
        from openpyxl.formatting.rule import CellIsRule
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.worksheet.datavalidation import DataValidation
    except ImportError:
        print("openpyxl is not installed: only the CSV was written (pip install openpyxl for the Excel version).")
        return None
    font, bold = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True)
    title = Font(name="Arial", size=14, bold=True)
    yellow = PatternFill("solid", fgColor="FFF2CC")
    edge = Border(bottom=Side(style="thin", color="BFBFBF"))

    wb = Workbook()
    info = wb.active
    info.title = "How to rate"
    info.column_dimensions["A"].width = 16
    info.column_dimensions["B"].width = 110
    notes = [
        ("Blind read", "", title),
        ("What to do", "Rate every row on the Rate sheet. Fill in only the yellow columns with y or n from the drop-down; "
                       "leave a cell empty when unsure. Notes are optional.", None),
        ("Blind", "The model names are hidden. Do not open blind-key.json, or compare sheets, until both raters are done.", None),
        *((f"{k.capitalize()}?", rule, None) for k, rule in RATING_RULES.items()),
        ("Example", "Evidence: F9: Died in Bridge after 15.5 s with 2 unused grenades (Flashbang, Incendiary Grenade).", None),
        ("", "Answer: You died in Bridge with a flashbang and a molotov still unused [F9]. This cost your team the round.", None),
        ("", "Correct? n (the lost round is not in the evidence)   Useful? y   Natural? y", None),
        ("When done", "Save as .xlsx under your name (for example blind-pawel.xlsx), then score both sheets:", None),
        ("", "apps\\api\\.venv\\Scripts\\python -m eval.compare_models ratings blind-pawel.xlsx blind-aleks.xlsx "
             "--key eval\\results\\<folder>\\blind-key.json", None),
    ]
    for r, (label, text, style) in enumerate(notes, 1):
        info.cell(r, 1, label).font = style or bold
        cell = info.cell(r, 2, text)
        cell.font, cell.alignment = font, Alignment(wrap_text=True, vertical="top")

    ws = wb.create_sheet("Rate")
    for c, (name, width) in enumerate(zip(XLSX_HEADERS, XLSX_WIDTHS, strict=True), 1):
        cell = ws.cell(1, c, name)
        cell.font, cell.alignment = bold, Alignment(wrap_text=True, vertical="center")
        cell.fill = yellow if name.endswith("?") else PatternFill("solid", fgColor="D9D9D9")
        ws.column_dimensions[cell.column_letter].width = width
    for r, values in enumerate(table, 2):
        lines = 1
        for c, value in enumerate(values, 1):
            cell = ws.cell(r, c, value)
            cell.font, cell.border = font, edge
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if XLSX_HEADERS[c - 1].endswith("?"):
                cell.fill, cell.alignment = yellow, Alignment(horizontal="center", vertical="top")
            # Excel does not grow rows for wrapped text in a file it did not write, so size them here
            per_line = max(1, int(XLSX_WIDTHS[c - 1] * 1.15))
            lines = max(lines, sum(-(-len(part) // per_line) or 1 for part in str(value).split("\n")))
        ws.row_dimensions[r].height = min(409, 13.5 * lines + 4)
    last = len(table) + 1
    choice = DataValidation(type="list", formula1='"y,n"', allow_blank=True, showErrorMessage=True,
                            errorTitle="y or n", error="Choose y or n, or leave the cell empty.")
    ws.add_data_validation(choice)
    choice.add(f"G2:I{last}")
    green, red = PatternFill("solid", fgColor="C6EFCE"), PatternFill("solid", fgColor="FFC7CE")
    ws.conditional_formatting.add(f"G2:I{last}", CellIsRule(operator="equal", formula=['"y"'], fill=green))
    ws.conditional_formatting.add(f"G2:I{last}", CellIsRule(operator="equal", formula=['"n"'], fill=red))
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:J{last}"
    wb.save(path)
    return path


YES = {"y", "yes", "t", "tak", "1", "true"}
NO = {"n", "no", "nie", "0", "false"}


def _xlsx_rows(path: Path) -> list[dict[str, str]]:
    """The Rate sheet (or the first sheet) of a workbook as dicts, with the standard library only."""
    import zipfile
    from xml.etree import ElementTree as ET

    m = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            shared = ["".join(t.text or "" for t in si.iter(f"{m}t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        sheets = ET.fromstring(z.read("xl/workbook.xml")).find(f"{m}sheets")
        chosen = next((s for s in sheets if s.get("name") == "Rate"), sheets[0])
        rid = chosen.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        target = next(r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")) if r.get("Id") == rid)
        data = ET.fromstring(z.read(target.lstrip("/") if target.startswith("/") else f"xl/{target}"))
    grid = []
    for row in data.iter(f"{m}row"):
        cells = {}
        for c in row.findall(f"{m}c"):
            kind, v = c.get("t"), c.find(f"{m}v")
            if kind == "inlineStr":
                value = "".join(t.text or "" for t in c.iter(f"{m}t"))
            else:
                value = "" if v is None else (shared[int(v.text)] if kind == "s" else v.text or "")
            cells[re.match(r"[A-Z]+", c.get("r")).group()] = value
        grid.append(cells)
    header = grid[0] if grid else {}
    return [{name: row.get(col, "") for col, name in header.items()} for row in grid[1:]]


def _read_sheet(path: str) -> dict[str, dict[str, int]]:
    if path.lower().endswith(".xlsx"):
        rows = _xlsx_rows(Path(path))
    else:
        text = Path(path).read_text(encoding="utf-8-sig")
        header = text.split("\n", 1)[0]
        # Excel with a Polish locale saves with semicolons
        rows = list(csv.DictReader(io.StringIO(text), delimiter=";" if header.count(";") > header.count(",") else ","))
    sheet: dict[str, dict[str, int]] = {}
    for raw in rows:
        row = {k.strip().lower().rstrip("?"): v for k, v in raw.items() if k}  # "Correct?" in the workbook, "correct" in the CSV
        marks = {}
        for col in RATINGS:
            value = (row.get(col) or "").strip().lower()
            if value in YES or value in NO:
                marks[col] = int(value in YES)
        if marks:
            sheet[row["id"]] = marks
    return sheet


def _kappa(a: list[int], b: list[int]) -> float | None:
    """Cohen's kappa for two raters' yes/no marks on the same answers."""
    if not a:
        return None
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b, strict=True)) / n
    pa, pb = sum(a) / n, sum(b) / n
    expected = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if expected == 1 else round((observed - expected) / (1 - expected), 2)


def ratings(args: argparse.Namespace) -> str:
    key = json.loads(Path(args.key).read_text(encoding="utf-8"))
    sheets = {Path(p).stem: _read_sheet(p) for p in args.sheets}
    labels = list(dict.fromkeys(v["label"] for v in key.values()))
    langs = sorted({v["lang"] for v in key.values()})
    lines = [
        "# Blind ratings",
        "",
        f"Raters: {', '.join(sheets)}. Each cell is yes / rated, over every rater.",
        "",
        "| | " + " | ".join(labels) + " |",
        "|---|" + "---|" * len(labels),
    ]
    for col in RATINGS:
        for lang in (None, *langs):
            cells = []
            for label in labels:
                marks = [s[i][col] for s in sheets.values() for i, k in key.items()
                         if k["label"] == label and (lang is None or k["lang"] == lang) and col in s.get(i, {})]
                cells.append(f"{sum(marks)}/{len(marks)}" if marks else "–")
            lines.append(f"| {col if lang is None else '  ' + lang} | " + " | ".join(cells) + " |")
    if len(sheets) >= 2:
        (n1, s1), (n2, s2) = list(sheets.items())[:2]
        lines += ["", f"Agreement between {n1} and {n2}:", ""]
        for col in RATINGS:
            both = [i for i in s1 if i in key and col in s1[i] and col in s2.get(i, {})]
            a, b = [s1[i][col] for i in both], [s2[i][col] for i in both]
            same = sum(x == y for x, y in zip(a, b, strict=True))
            lines.append(f"- {col}: {same}/{len(both)} the same, Cohen's kappa {_kappa(a, b)}")
    text = "\n".join(lines)
    out = Path(args.out) if args.out else Path(args.key).with_name("ratings.md")
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"Wrote {out}")
    return text


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("run", help="Run the coach jobs with the model llama-server is serving")
    p.add_argument("--match-id", required=True)
    p.add_argument("--player", help="Steam id (default: the match's selected player)")
    p.add_argument("--label", required=True, help="Name for this run, e.g. gemma-4-12b")
    p.add_argument("--baseline", action="store_true", help="No model: code ranker and finding templates")
    p.add_argument("--player-jobs", action="store_true", help="Also the Coach page jobs over all the player's matches")
    p.add_argument("--langs", default="en,pl")
    p.add_argument("--repeat", type=int, default=1, help="Repeat explanations and Ask to average out sampling noise")
    p.add_argument("--base-url", help="Default RR_LLM_BASE_URL")
    p.add_argument("--model", help="Default RR_LLM_MODEL")
    p.add_argument("--sampling", help="auto, qwen3, gemma, ministral or gpt-oss (default RR_LLM_SAMPLING)")
    p.add_argument("--out", help="Default eval/results/<label>.json")
    p.set_defaults(func=run)
    r = sub.add_parser("report", help="Markdown table from run files (runs with the same label are merged)")
    r.add_argument("results", nargs="+")
    r.add_argument("--out", help="Default eval/results/comparison.md")
    r.set_defaults(func=report)
    b = sub.add_parser("blind", help="Anonymised rating sheet (CSV) and its key from run files")
    b.add_argument("results", nargs="+")
    b.add_argument("--out-dir", default=str(RESULTS_DIR))
    b.add_argument("--items", type=int, default=10, help="Questions to sample; every model's answer to each is rated")
    b.add_argument("--labels", help="Comma-separated labels to rate (default: every model)")
    b.add_argument("--seed", type=int, default=1)
    b.set_defaults(func=blind)
    s = sub.add_parser("ratings", help="Score filled-in rating sheets against the key")
    s.add_argument("sheets", nargs="+", help="One filled copy of blind-sheet.xlsx (or .csv) per rater")
    s.add_argument("--key", required=True)
    s.add_argument("--out", help="Default ratings.md next to the key")
    s.set_defaults(func=ratings)
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
