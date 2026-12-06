"""Verifier for everything the model writes (AI Coach plan §6.3).

Code decides what happened; this module checks that the model's text only
says what the code found:

- citations: every ``[F..]``, ``[m..]``, ``[K..]`` token exists for this match
  and player; ``[t:..]`` lies inside the round, and is refused where no round
  is known (the Coach page across matches).
- numbers: every number in the text matches a value in the cited findings'
  evidence, their round stats, or the question's context; a cited time backs
  only clock times and seconds (tolerance: the precision the number is
  written with, and 2 %).
- facts carry citations: a sentence with a number or a callout must cite.
- language: the answer is in the requested language (a stopword score; swap
  for lingua/fastText if the evaluation shows it misfires).

Moment picks get their own check (``verify_moments``). On failure the jobs
make one repair attempt with the error list, then fall back to templates
(``fallback_text``).
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any

from app.analysis.ranker import (
    LEAD_KIND, LEAD_S, MAX_SAME, MIN_EACH, MIN_GAP_S, MIN_MOMENTS, TAIL_S, TARGET, moment_type, play_window,
    rank_moments,
)
from app.coach.templates import render
from app.models.contracts import Finding, RoundStats, SelectedMoment

# One token: a finding (F12, or M2:F12 for another match on the Coach page), moment, passage or time
_TOKEN = r"(?:(?:M\d+:)?F\d+|m\d+|K\d+|t:\d+(?:\.\d+)?)"
CITATION_RE = re.compile(rf"\[({_TOKEN}(?:\s*,\s*{_TOKEN})*)\]")
FINDING_TOKEN_RE = re.compile(r"(?:M\d+:)?F\d+")
# A number not glued to a word before it (AK-47, M4A1 and F12 are not numbers)
NUMBER_RE = re.compile(r"(?<![A-Za-z0-9_\-.,:])(\d{1,3}(?:[ .,]\d{3})+(?![\d])|\d+(?:[.,]\d+)?)")
# Glue between two numbers ("1v5", "2x3", "3:7", "13-8") or a bare "t:" before one; split so each
# number is checked. A letter before the glue (AK-47, UMP-45, M2:F12) leaves the name alone.
GLUE_RE = re.compile(r"(?<=\d)[vVxX:\-](?=\d)|\bt:(?=\d)")
# The only CS2 weapon names whose digits stand apart from a letter
SPACED_WEAPON_RE = re.compile(r"\b(?:SG\s?553|SSG\s?08)\b", re.I)
CLOCK_RE = re.compile(r"(?<![\d:])(\d{1,2}):(\d{2})(?![\d:])")
# A unit after a number that makes it seconds, the only numbers a cited [t:..] backs
SECONDS_RE = re.compile(r"\s?(?:s|secs?|seconds?|sek\w*|seconden?)\b", re.I)
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[A-ZĄĆĘŁŃÓŚŹŻ\"'(\[])")
# "round 5" / "rundzie 5" / "ronde 5": a reference to a round, not a measured fact
ROUND_REF_RE = re.compile(r"\b(?:rounds?|rund\w*|ronde\w*)\s+(\d{1,2})\b", re.I)

CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")
# Tool-call syntax a model sometimes writes into its prose instead of calling the tool
TOOL_MARKUP_RE = re.compile(r"</?tool_call>|<\|[a-z_]+\|>|\{\s*\"(?:name|arguments)\"\s*:")

# "1. " / "2) " starting a line of a numbered answer: a step number, not a fact or a sentence
LIST_MARK_RE = re.compile(r"(?m)^[ \t]*\d{1,2}[.)](?:[ \t]+|$)")
# The answer's way of saying the knowledge cards do not cover the question (en, pl, nl), or, before the
# player has an analysed match, that they need to add one (jobs.ADD_MATCH_SENTENCE)
NO_NOTES_RE = re.compile(
    r"\bno notes\b|\b(?:nie mam|nie ma|brak)\b[^.!?]{0,40}\bnotat\w*|\bgeen (?:notities|aantekeningen)\b"
    r"|\badd a match\b|\bdodaj mecz\b|\bvoeg eerst een wedstrijd toe\b", re.I
)
NO_KNOWLEDGE_CITATION = (
    "This advice cites nothing. Cite the knowledge card each piece of advice comes from, e.g. [K12], "
    "or the finding it is about; if the cards do not cover the question, say in one sentence that the coach has no notes on that."
)

MAX_WINDOW_S = 30.0


@dataclass
class VerifyContext:
    """What the text may refer to."""

    findings: dict[str, Finding]
    round_stats: dict[int, RoundStats] = field(default_factory=dict)
    moment_ids: set[str] = field(default_factory=set)
    # Moment id -> the findings it covers; citing [m3] backs their numbers, not the 3
    moment_findings: dict[str, list[str]] = field(default_factory=dict)
    # RAG passages the tools returned in this run: id -> text (T32)
    knowledge: dict[str, str] = field(default_factory=dict)
    round_durations: dict[int, float] = field(default_factory=dict)
    # Numbers the user or the Studio context supplied (question text, round, t)
    extra_numbers: set[float] = field(default_factory=set)
    # Numbers get_player_history / get_match_totals returned in this run: no finding to cite
    summary_numbers: set[float] = field(default_factory=set)
    zones: set[str] = field(default_factory=set)
    # The player's match refs (M1…) on the Coach page; empty for one match, which skips the match checks
    match_refs: set[str] = field(default_factory=set)

    @classmethod
    def build(
        cls,
        findings: list[Finding],
        round_stats: list[RoundStats] | None = None,
        moments: list[SelectedMoment] | None = None,
        round_durations: dict[int, float] | None = None,
        extra_numbers: set[float] | None = None,
    ) -> VerifyContext:
        return cls(
            findings={f.id: f for f in findings},
            round_stats={s.round: s for s in round_stats or []},
            moment_ids={m.id for m in moments or []},
            moment_findings={m.id: list(m.finding_ids) for m in moments or []},
            round_durations=dict(round_durations or {}),
            extra_numbers=set(extra_numbers or set()),
            zones={f.zone for f in findings if f.zone},
        )


@dataclass
class TextCheck:
    ok: bool
    errors: list[str]
    citations: list[str]
    finding_ids: list[str]


def is_finding_token(token: str) -> bool:
    return FINDING_TOKEN_RE.fullmatch(token) is not None


def citations_in(text: str) -> list[str]:
    out: list[str] = []
    for group in CITATION_RE.findall(text):
        for token in re.split(r"\s*,\s*", group):
            if token not in out:
                out.append(token)
    return out


ROUND_NAMED_RE = re.compile(r"\b(?:rounds?|rund\w*|rondes?)\s+(\d{1,2})\b|\b(\d{1,2})\.?\s+(?:round|rund\w*|ronde)\b", re.I)


def _round_mismatches(text: str, ctx: VerifyContext) -> list[str]:
    """A round named just before a finding citation must be that finding's round. Live Gemma wrote
    "in T upper during round 3 [M7:F6]" with F6 in round 18: right place, wrong finding."""
    errors: list[str] = []
    last = 0
    for m in CITATION_RE.finditer(text):
        # Only the part of the sentence that leads up to this citation
        segment = SENTENCE_RE.split(text[last:m.start()])[-1]
        last = m.end()
        ids = [c for c in citations_in(m.group(0)) if is_finding_token(c) and c in ctx.findings]
        named = {int(a or b) for a, b in ROUND_NAMED_RE.findall(segment)}
        rounds = {ctx.findings[c].round for c in ids}
        if ids and named and not named & rounds:
            errors.append(
                f"The text says round {', '.join(map(str, sorted(named)))} but [{', '.join(ids)}] is from round "
                f"{', '.join(map(str, sorted(rounds)))}. Cite the finding from the round you name, or correct the round."
            )
    return errors


# A match ref in the prose (M7) rather than in a citation; the M249 is a gun
BARE_MATCH_REF_RE = re.compile(r"\bM(?!249\b)\d+\b")
# A claim about every one of the player's matches (en, pl, nl), but not "every match on Anubis"
ALL_MATCHES_RE = re.compile(
    r"(?:\b(?:every|each)\s+(?:(?:one\s+)?of\s+)?(?:your\s+|the\s+)?(?:analy[sz]ed\s+)?match(?:es)?\b"
    r"|\ball\s+(?:of\s+)?(?:your\s+|the\s+)?(?:\d+\s+)?(?:analy[sz]ed\s+)?matches\b"
    r"|\bkażd\w*\s+mecz\w*\b|\bwszystki\w*\s+(?:(?:twoich|swoich|\d+)\s+)?mecz\w*\b"
    r"|\belke\s+wedstrijd\b|\balle\s+(?:\d+\s+)?wedstrijden\b)"
    r"(?!\s+(?:on|na|op)\s+(?:de_)?(?:ancient|anubis|mirage))",
    re.I,
)


def _match_claims(text: str, ctx: VerifyContext, finding_ids: list[str]) -> list[str]:
    """Coach page answers: match refs belong in citations (the page shows those as chips, never a bare
    "M7"), and "every match" needs a finding from each. The live model wrote "in every analysed match: M1, M2,
    M3, M5, M6, M7, and M8" for a player with 8 matches."""
    errors: list[str] = []
    bare = list(dict.fromkeys(BARE_MATCH_REF_RE.findall(re.sub(r"\[[^\]]*\]", " ", text))))
    if bare:
        errors.append(
            f"The text names {', '.join(bare)} outside a citation, and the player does not see match numbers. "
            f"Cite the finding instead, e.g. [{bare[0]}:F3], or leave the match number out."
        )
    claim = ALL_MATCHES_RE.search(text)
    cited = {c.split(":", 1)[0] for c in finding_ids} & ctx.match_refs
    if claim and cited != ctx.match_refs:
        errors.append(
            f'The text says "{claim.group(0)}" but cites findings from {len(cited)} of the player\'s '
            f"{len(ctx.match_refs)} matches. Cite a finding from each match, or do not claim every match."
        )
    return errors


def verify_text(
    text: str,
    ctx: VerifyContext,
    lang: str,
    *,
    require_citation: bool = True,
    max_sentences: int | None = None,
) -> TextCheck:
    errors: list[str] = []
    text = LIST_MARK_RE.sub("", text.strip())
    if not text:
        return TextCheck(False, ["The answer is empty."], [], [])

    cites = citations_in(text)
    finding_ids = [c for c in cites if is_finding_token(c)]
    for c in cites:
        if is_finding_token(c) and c not in ctx.findings:
            errors.append(f"[{c}] is not a finding of this player in this match.")
        elif c.startswith("m") and c not in ctx.moment_ids:
            errors.append(f"[{c}] is not one of the selected moments.")
        elif c.startswith("K") and c not in ctx.knowledge:
            errors.append(f"[{c}] is not a knowledge passage returned by a tool. Remove it, or call search_knowledge and cite an id it returns.")
        elif c.startswith("t:"):
            t = float(c[2:])
            longest = max(ctx.round_durations.values(), default=None)
            if longest is None:
                errors.append(f"[{c}] cannot be checked here because no round is known. Cite a finding instead.")
            elif t > longest + 1:
                errors.append(f"[{c}] is later than the end of the round.")
    if require_citation and not finding_ids:
        errors.append("Cite at least one finding, e.g. [F12].")
    # Map and tactics advice must come from the cards: with cards in this run, an answer citing
    # nothing is advice from memory, unless it is a short "no notes on that"
    sentences = [s for s in SENTENCE_RE.split(text) if s.strip()]
    if ctx.knowledge and not cites and not (NO_NOTES_RE.search(text) and len(sentences) <= 2):
        errors.append(NO_KNOWLEDGE_CITATION)

    allowed = _allowed_numbers(ctx, [c for c in finding_ids if c in ctx.findings], cites)
    with_times = allowed + [float(c[2:]) for c in cites if c.startswith("t:")]
    plain = CITATION_RE.sub(" ", text)
    for mm, ss in CLOCK_RE.findall(plain):
        seconds = int(mm) * 60 + int(ss)
        if not any(abs(seconds - v) <= 1 for v in with_times):
            errors.append(f"The time {mm}:{ss} does not match any cited time; cite times as [t:..].")
    scanned = _scannable(CLOCK_RE.sub(" ", plain))
    for m in NUMBER_RE.finditer(scanned):
        raw = m.group(1)
        value, tol = _parse_number(raw)
        pool = with_times if SECONDS_RE.match(scanned, m.end()) else allowed
        if not any(abs(value - v) <= max(tol, 0.02 * abs(v)) for v in pool):
            errors.append(f"The number {raw} is not in the cited findings or round stats. Remove it or cite the finding that has it.")

    errors += _round_mismatches(text, ctx)
    if ctx.match_refs:
        errors += _match_claims(text, ctx, finding_ids)

    if max_sentences is not None and len(sentences) > max_sentences:
        errors.append(f"Use at most {max_sentences} sentences (found {len(sentences)}).")
    for s in sentences:
        body = CITATION_RE.sub(" ", s)
        # Outcome findings do not measure technique. This deliberately narrow
        # guard covers a failure observed in the live Qwen audit; it is not a
        # general semantic-entailment verifier.
        technique = re.search(
            r"\b(?:your|twoj\w*|twój|je|jouw)\s+(?:movement|aim|accuracy|positioning|ruch\w*|celno\w*|ustawieni\w*|beweging\w*)"
            r"[^.!?]{0,100}\b(?:effective|correct|good|poor|bad|skuteczn\w*|poprawn\w*|błędn\w*|goed|slecht)\b", body, re.I)
        qualified = re.search(r"cannot|can't|does not prove|not automatically|not necessarily|nie można|nie oznacza|nie dowodzi|niet automatisch", body, re.I)
        if technique and not qualified:
            errors.append('Do not infer movement, aim or positioning quality from kills or outcomes. State the observed outcome and say technique cannot be established from these findings.')
        if lang == 'pl' and re.search(r'\b(?:cios\w*|uderze\w*)\b', body, re.I) and any(
            ctx.findings[c].detector == 'good_plays' and 'kill' in ctx.findings[c].template
            for c in citations_in(s) if c in ctx.findings
        ):
            errors.append('A kill finding records zabójstwa/eliminacje, not ciosy or uderzenia. Use correct Polish game terminology.')
        # Naming the round the player asked about ("this data only covers round 5") needs no citation
        unrounded = ROUND_REF_RE.sub(lambda m: " " if float(m.group(1)) in ctx.extra_numbers else m.group(0), body)
        numbers = _numbers(CLOCK_RE.sub(" ", unrounded))
        names_zone = any(z in body for z in ctx.zones)
        states_fact = bool(numbers) or names_zone
        # A sentence quoting only history or match totals has no finding to cite
        from_history = bool(numbers) and not names_zone and all(
            any(abs(_parse_number(n)[0] - v) <= 1e-6 for v in ctx.summary_numbers) for n in numbers
        )
        if states_fact and not from_history and not CITATION_RE.search(s):
            errors.append(f"This sentence states a fact without a citation: {s.strip()[:80]!r}. Cite the finding it comes from, or leave the number and callout out.")

    if CYRILLIC_RE.search(text):
        errors.append("Use Latin letters only; the text contains Cyrillic characters.")
    leaked = tool_text_in(text)
    if leaked:
        errors.append(f"Do not write tool calls as text ({leaked!r}); call the tool, then answer in plain sentences.")
    if "\u2014" in text:
        errors.append("Do not use em dashes; use a comma or a full stop instead.")

    detected = detect_language(plain)
    if detected is not None and detected != lang:
        errors.append(f"Write in {LANGUAGE_NAMES[lang]}; the answer reads as {LANGUAGE_NAMES[detected]}.")

    # De-duplicate, keep order
    errors = list(dict.fromkeys(errors))
    return TextCheck(not errors, errors, cites, finding_ids)


def tool_names() -> set[str]:
    from app.coach.tools import TOOLS

    return set(TOOLS)


def tool_text_in(text: str) -> str | None:
    """The first tool name or tool-call markup written into the text, if any."""
    m = TOOL_MARKUP_RE.search(text)
    if m:
        return m.group(0)
    for name in sorted(tool_names()):
        m = re.search(rf"(?<![A-Za-z0-9_]){re.escape(name)}(?![A-Za-z0-9_])", text)
        if m:
            return m.group(0)
    return None


def autocite(text: str, ctx: VerifyContext, candidates: list[str]) -> str:
    """Add the missing ``[F..]`` to a fact sentence when one candidate finding's evidence holds all
    its numbers, or, in a sentence without numbers, the callout it names.

    Qwen often quotes a finding's number correctly but leaves the citation off, and coaching
    advice names the finding's callout ("flash A main first"). The number or callout still has
    to match that finding, so this only repairs the missing token. The finding's round, time and
    round stats do not count: they match too many invented numbers ("15 m" for a death at 15.5 s).
    """
    ids = [c for c in dict.fromkeys(citations_in(text) + list(candidates)) if c in ctx.findings]
    if not ids:
        return text
    out = []
    for s in SENTENCE_RE.split(text.strip()):
        body = CITATION_RE.sub(" ", LIST_MARK_RE.sub("", s))
        numbers = [_parse_number(n) for n in _numbers(CLOCK_RE.sub(" ", body))]
        if not CITATION_RE.search(s):
            fid = next((fid for fid in ids if (
                all(any(abs(v - a) <= max(tol, 0.02 * abs(a)) for a in _evidence_numbers(ctx, fid)) for v, tol in numbers)
                if numbers else ctx.findings[fid].zone and ctx.findings[fid].zone in body)), None)
            if fid:
                m = re.search(r"[.!?]*\s*$", s)
                cut = m.start() if m else len(s)
                s = f"{s[:cut]} [{fid}]{s[cut:]}"
        out.append(s)
    return " ".join(out)


def _parse_number(raw: str) -> tuple[float, float]:
    """Value and rounding tolerance. '4,700' and '4 700' are thousands; '1,5' is 1.5."""
    if re.fullmatch(r"\d{1,3}(?:[ .,]\d{3})+", raw):
        return float(re.sub(r"[ .,]", "", raw)), 0.5
    s = raw.replace(",", ".")
    decimals = len(s.split(".")[1]) if "." in s else 0
    return float(s), 0.5 * 10 ** (-decimals) + 1e-9


def _numbers_in(value: Any) -> list[float]:
    if isinstance(value, bool):
        return []
    if isinstance(value, (int, float)):
        return [float(value)]
    if isinstance(value, str):
        return [_parse_number(n)[0] for n in _numbers(value)]
    return []


def _scannable(text: str) -> str:
    """Text to scan for numbers: weapon names (SG 553) out, glued numbers ("1v5", "3:7", "t:99.9") split."""
    return GLUE_RE.sub("/", SPACED_WEAPON_RE.sub(" ", text))


def _numbers(text: str) -> list[str]:
    return NUMBER_RE.findall(_scannable(text))


def _evidence_numbers(ctx: VerifyContext, fid: str) -> set[float]:
    return {n for v in ctx.findings[fid].evidence.values() for n in _numbers_in(v)}


def _allowed_numbers(ctx: VerifyContext, finding_ids: list[str], cites: list[str]) -> list[float]:
    allowed: set[float] = set(ctx.extra_numbers) | ctx.summary_numbers
    rounds: set[int] = set()
    covered = [fid for c in cites for fid in ctx.moment_findings.get(c, []) if fid in ctx.findings]
    for fid in dict.fromkeys(finding_ids + covered):
        f = ctx.findings[fid]
        rounds.add(f.round)
        allowed.update({float(f.round), round(f.t, 1), float(round(f.t))})
        for v in f.evidence.values():
            allowed.update(_numbers_in(v))
    for rnd in rounds:
        stats = ctx.round_stats.get(rnd)
        if stats:
            for v in stats.model_dump().values():
                allowed.update(_numbers_in(v))
    for c in cites:
        # A cited [t:..] backs only clock times and seconds (checked in verify_text); a cited [m..]
        # backs its findings (above), never its own number
        if c.startswith("K") and c in ctx.knowledge:
            allowed.update(_numbers_in(ctx.knowledge[c]))
    return sorted(allowed)


# --- language ------------------------------------------------------------

LANGUAGE_NAMES = {"en": "English", "pl": "Polish", "nl": "Dutch"}

_STOPWORDS = {
    "en": {
        "the", "you", "your", "and", "to", "of", "a", "an", "in", "was", "were", "with", "for", "on", "that", "it", "not", "is", "at", "after", "before", "when", "this", "from", "had", "have", "no", "nobody", "could", "would", "should", "there", "their", "they", "by"
    },
    "pl": {
        "i", "w", "z", "na", "się", "nie", "to", "że", "do", "po", "jest", "był", "była", "było", "bez", "od", "przy", "ale", "jak", "za", "co", "twój", "twoja", "twoje", "ci", "cię", "tylko", "już", "gdy", "kiedy", "ten", "ta", "tym", "tej", "przez", "nikt", "żaden", "możesz"
    },
    "nl": {
        "het", "een", "van", "je", "niet", "de", "dat", "is", "op", "met", "voor", "zijn", "naar", "bij", "geen", "ook", "maar", "als", "er", "te", "wat", "jij", "jouw", "was", "waren", "werd", "door", "na", "nog", "toen", "hebt", "heeft", "kon", "zonder"
    },
}
_POLISH_CHARS = set("ąćęłńśźż")


def detect_language(text: str) -> str | None:
    """Best guess among en/pl/nl, or None when the text is too short to tell."""
    words = re.findall(r"[a-ząćęłńóśźż']+", text.lower())
    if len(words) < 4:
        return None
    scores = {lang: sum(1 for w in words if w in sw) for lang, sw in _STOPWORDS.items()}
    scores["pl"] += 2 * sum(1 for ch in text.lower() if ch in _POLISH_CHARS)
    best = max(scores, key=lambda k: scores[k])
    ranked = sorted(scores.values(), reverse=True)
    if ranked[0] < 2 or ranked[0] == ranked[1]:
        return None
    return best


# --- moment picks ----------------------------------------------------------


@dataclass
class MomentCheck:
    ok: bool
    errors: list[str]
    moments: list[SelectedMoment]


def verify_moments(picks: list[dict[str, Any]], findings: list[Finding]) -> MomentCheck:
    by_id = {f.id: f for f in findings}
    errors: list[str] = []
    moments: list[SelectedMoment] = []

    # What is achievable: the code ranker's picks respect the same gap rule,
    # so their count and mix are the bar when findings are scarce.
    feasible = rank_moments(findings)
    lead_kinds = {k: sum(1 for m in feasible if m.kind == k) for k in LEAD_KIND}
    need = min(MIN_MOMENTS, len(feasible))
    if len(picks) < need or len(picks) > TARGET:
        errors.append(f"Pick {need}-{TARGET} moments; got {len(picks)}.")

    placed: list[tuple[int, float, int, float, float, set[str]]] = []
    kinds = {k: 0 for k in LEAD_KIND}
    for i, p in enumerate(picks, start=1):
        label = f"Moment {i}"
        try:
            rnd = int(p["round"])
            t0, t1 = float(p["t0"]), float(p["t1"])
            ids = [str(x) for x in p.get("findingIds") or p.get("finding_ids") or []]
            kind = str(p["kind"])
            because = str(p.get("pickedBecause") or p.get("picked_because") or "")
        except (KeyError, TypeError, ValueError):
            errors.append(f"{label}: needs round, t0, t1, findingIds, kind and pickedBecause.")
            continue
        if kind not in kinds:
            errors.append(f"{label}: kind must be mistake, good or review.")
            continue
        if not ids:
            errors.append(f"{label}: cite at least one finding.")
            continue
        unknown = [x for x in ids if x not in by_id]
        if unknown:
            errors.append(f"{label}: unknown findings {', '.join(unknown)}.")
            continue
        cited = [by_id[x] for x in ids]
        if any(f.round != rnd for f in cited):
            errors.append(f"{label}: all findings must be from round {rnd}.")
            continue
        if not (0 <= t0 < t1) or t1 - t0 > MAX_WINDOW_S:
            errors.append(f"{label}: window must satisfy 0 <= t0 < t1 and last at most {MAX_WINDOW_S:.0f} s.")
            continue
        outside = [f.id for f in cited if not (t0 - 0.5 <= f.t <= t1 + 0.5)]
        if outside:
            errors.append(f"{label}: findings {', '.join(outside)} are outside {t0}-{t1} s.")
            continue
        if not any(f.kind == LEAD_KIND[kind] for f in cited):
            errors.append(f"{label}: kind {kind} needs at least one {LEAD_KIND[kind]} finding.")
            continue
        proven = [f.kind for f in cited if f.kind in ("mistake", "good")]
        if kind == "review" and proven:
            errors.append(f"{label}: a review moment cites no mistake or good finding; use kind {proven[0]}.")
            continue
        if not any(c in ids for c in citations_in(because)):
            errors.append(f"{label}: pickedBecause must cite one of its findings, e.g. [{ids[0]}].")
            continue
        lead = min((f for f in cited if f.kind == LEAD_KIND[kind]), key=lambda f: -f.severity)
        lasting = [f for f in cited if f.span]
        if lasting:  # The model sees only t; code widens the clip to show each lasting play in full.
            w0, w1 = play_window(lasting)
            t0, t1 = min(t0, w0), max(t1, w1)
        for other_round, other_t, j, other_t0, other_t1, other_ids in placed:
            if set(ids) & other_ids:
                errors.append(f"{label}: repeats findings from moment {j}.")
                break
            if other_round == rnd and abs(other_t - lead.t) < MIN_GAP_S:
                errors.append(f"{label}: too close to moment {j} (same round, under {MIN_GAP_S:.0f} s apart).")
                break
            if other_round == rnd and max(t0, other_t0) < min(t1, other_t1):
                errors.append(f"{label}: overlaps the clip window of moment {j}.")
                break
        else:
            placed.append((rnd, lead.t, i, t0, t1, set(ids)))
            kinds[kind] += 1
            moments.append(
                SelectedMoment(
                    id="",
                    round=rnd,
                    t0=round(t0, 2),
                    t1=round(t1, 2),
                    finding_ids=ids,
                    kind=kind,  # type: ignore[arg-type]
                    picked_because=because.strip(),
                    score=round(max(f.severity for f in cited), 3),
                    source="agent",
                )
            )

    for kind, name in (("mistake", "mistakes"), ("good", "good plays")):
        want = min(MIN_EACH, lead_kinds[kind])
        if kinds[kind] < want:
            errors.append(f"Include at least {want} {name}; got {kinds[kind]}.")
    # Review moments only fill mistake slots the match cannot fill (as the ranker does)
    allowed = MIN_EACH - min(MIN_EACH, lead_kinds["mistake"])
    if kinds["review"] > allowed:
        errors.append(f"At most {allowed} review moments: they only fill missing mistakes, and the match has {lead_kinds['mistake']}.")
    # Count every pick with known findings, even ones failing another rule, so one repair can fix all
    types: dict[tuple[str, str], int] = {}
    for p in picks:
        try:
            kind = str(p["kind"])
            leaders = [by_id[str(x)] for x in p.get("findingIds") or p.get("finding_ids") or [] if str(x) in by_id]
        except (KeyError, TypeError, AttributeError):
            continue
        leaders = [f for f in leaders if f.kind == LEAD_KIND.get(kind)]
        if leaders:
            key = (kind, moment_type(max(leaders, key=lambda f: f.severity)))
            types[key] = types.get(key, 0) + 1
    # The ranker takes a third of one type when nothing else fits; never reject what it would pick
    ranked = Counter((m.kind, moment_type(by_id[m.finding_ids[0]])) for m in feasible)
    for (kind, typ), n in types.items():
        others = sorted({moment_type(f) for f in findings if f.kind == LEAD_KIND[kind]} - {typ})
        most = max(MAX_SAME, ranked[(kind, typ)])
        if n > most and others:
            errors.append(f"At most {most} {kind} moments may be about {typ}; got {n}. Use other findings, e.g. {', '.join(others[:4])}.")

    moments.sort(key=lambda m: (m.round, m.t0))
    moments = [m.model_copy(update={"id": f"m{i}"}) for i, m in enumerate(moments, start=1)]
    return MomentCheck(not errors, errors, moments)


KIND_NAMES = {"mistake": "a mistake", "good": "a good play", "review": "a review moment"}


def repair_moments(
    picks: list[dict[str, Any]], findings: list[Finding]
) -> tuple[list[dict[str, Any]], list[str]] | None:
    """Fit a near miss to the clip rules in code: each pick is valid on its own, but they clash or miss a kind.

    Like the ranker, the kinds the rules require are placed first (mistakes, then good plays): the model's
    picks of that kind, stronger first, then the code ranker's for what is still missing. The model's other
    picks follow while there is room. A pick that clashes with one already placed goes, and so does a
    supporting finding outside its pick's own window. Returns the new picks and what changed, for
    ``verify_moments`` to check again; None when a pick is wrong on its own (the model is asked again).
    """
    by_id = {f.id: f for f in findings}
    notes: list[str] = []

    def tidy(i: int, p: dict[str, Any]) -> dict[str, Any]:
        try:
            t0, t1, ids = float(p["t0"]), float(p["t1"]), [str(x) for x in p.get("findingIds") or []]
            leads = [by_id[x] for x in ids if x in by_id and by_id[x].kind == LEAD_KIND.get(p["kind"])]
        except (KeyError, TypeError, ValueError, AttributeError):
            return p
        if not leads:
            return p
        if not 0 <= t0 < t1 or t1 - t0 > MAX_WINDOW_S:  # the window the prompt asks for, around the lead
            lead = max(leads, key=lambda f: f.severity)
            t0, t1 = round(max(0.0, lead.t - LEAD_S), 2), round(lead.t + TAIL_S, 2)
            notes.append(f"set the window of moment {i} to {t0}-{t1} s")
            p = {**p, "t0": t0, "t1": t1}
        out = [x for x in ids if x in by_id and not t0 - 0.5 <= by_id[x].t <= t1 + 0.5]
        if not out or not any(by_id[x].kind == LEAD_KIND[p["kind"]] for x in ids if x in by_id and x not in out):
            return p
        notes.append(f"removed {', '.join(out)} from moment {i} (outside its window)")
        return {**p, "findingIds": [x for x in ids if x not in out]}

    picks = [tidy(i, p) for i, p in enumerate(picks, start=1)]
    if not picks or not all(verify_moments([p], findings).moments for p in picks):
        return None
    feasible = rank_moments(findings)
    want = {k: min(MIN_EACH, sum(m.kind == k for m in feasible)) for k in ("mistake", "good")}
    need = min(MIN_MOMENTS, len(feasible))

    def broken(ps: list[dict[str, Any]]) -> list[str]:  # the rules that adding moments cannot fix
        return [e for e in verify_moments(ps, findings).errors if not e.startswith(("Pick ", "Include at least"))]

    def count(kind: str) -> int:
        return sum(p["kind"] == kind for p in chosen)

    # By identity: a ranker pick can equal the model's, which copies the summary and the 5 s/3 s window
    number = {id(p): i for i, p in enumerate(picks, start=1)}
    handled: set[int] = set()

    def label(p: dict[str, Any]) -> str:
        return f"moment {number[id(p)]}" if id(p) in number else p["findingIds"][0]

    def place(p: dict[str, Any]) -> None:
        handled.add(id(p))
        errs = broken(chosen + [p])
        if not errs:
            chosen.append(p)
            if id(p) not in number:
                notes.append(f"added {p['findingIds'][0]} as {KIND_NAMES[p['kind']]}")
        elif id(p) in number:  # the ranker's own picks that do not fit are skipped silently
            why = (errs[0].split(": ", 1)[1] if errs[0].startswith("Moment") else errs[0]).split(";")[0].split(":")[0]
            if other := re.search(r"moment (\d+)", why):  # numbered within chosen + [p]
                why = why.replace(other.group(0), label(chosen[int(other.group(1)) - 1]))
            notes.append(f"dropped {label(p)} ({why.rstrip('.')})")

    # The window as the model writes it, from t; verify_moments widens it to show lasting plays in full
    pool = [{"round": r.round, "t0": round(max(0.0, min(by_id[x].t for x in r.finding_ids) - LEAD_S), 2),
             "t1": round(max(by_id[x].t for x in r.finding_ids) + TAIL_S, 2), "findingIds": r.finding_ids,
             "kind": r.kind, "pickedBecause": r.picked_because}
            for r in sorted(rank_moments(findings, 2 * TARGET), key=lambda m: -(m.score or 0.0))]
    mine = sorted(picks, key=lambda p: -(verify_moments([p], findings).moments[0].score or 0.0))
    chosen: list[dict[str, Any]] = []
    for source in (mine, pool):
        for kind in ("mistake", "good"):
            for p in source:
                if count(kind) >= want[kind]:
                    break
                if p["kind"] == kind and id(p) not in handled:
                    place(p)
    for p in mine:  # the model's other picks: extra mistakes and good plays, review moments
        if id(p) in handled:
            continue
        if len(chosen) < TARGET:
            place(p)
        else:
            notes.append(f"dropped {label(p)} (no room)")
    for p in pool:  # the count, when the rules ask for fewer of each kind
        if len(chosen) >= need:
            break
        if id(p) not in handled:
            place(p)
    return chosen, notes


# --- template fallback -------------------------------------------------------


def fallback_text(findings: list[Finding], lang: str, *, limit: int = 3) -> str:
    """Templated sentences with citations, in the requested language."""
    if not findings:
        return {
            "en": "No mistakes or good plays were detected in this round.",
            "pl": "W tej rundzie nie wykryto błędów ani dobrych zagrań.",
            "nl": "In deze ronde zijn geen fouten of goede acties gevonden.",
        }[lang]
    ranked = sorted(findings, key=lambda f: (f.kind not in ("mistake", "good"), -f.severity))[:limit]
    ranked.sort(key=lambda f: f.t)
    parts = []
    for f in ranked:
        sentence = render(f.template, lang, {**f.evidence, "zone": f.zone, "round": f.round}).rstrip()
        sentence = sentence.removesuffix(".")
        parts.append(f"{sentence} [{f.id}].")
    return " ".join(parts)
