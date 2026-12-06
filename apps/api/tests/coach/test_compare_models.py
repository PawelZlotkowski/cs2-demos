"""eval/compare_models.py end to end with the mock model (no GPU)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from app.coach.jobs import CoachJobs, SelectionOutcome
from app.coach.llm_client import MockLLMClient
from app.models.contracts import MomentExplanation
from app.repositories.matches import repo

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from eval import compare_models  # noqa: E402


class FakeModel(MockLLMClient):
    base_url = "http://llm/v1"
    sampling = "gemma"
    sampling_overrides: dict = {}


def test_run_keeps_moments_and_report_compares(analysed, tmp_path):
    mid, pid = analysed
    before = repo.analysis.moments(mid, pid)
    outs = []
    for label in ("qwen", "gemma"):
        args = argparse.Namespace(
            match_id=mid, player=None, label=label, langs="en,pl", repeat=1,
            base_url=None, model=None, sampling=None, out=str(tmp_path / f"{label}.json"),
        )
        outs.append(compare_models.run(args, llm=FakeModel(["no"] * 200, model=label)))

    assert repo.analysis.moments(mid, pid) == before
    result = json.loads(outs[0].read_text(encoding="utf-8"))
    assert result["selection"]["verified"] is False
    assert {a["lang"] for a in result["answers"]} == {"en", "pl"}
    explains = [a for a in result["answers"] if a["kind"] == "explain"]
    assert len(explains) == 2 * len(before) and not any(a["verified"] for a in explains)
    assert result["summary"]["byKind"]["explain"]["verified"] == f"0/{len(explains)}"

    text = compare_models.report(argparse.Namespace(results=[str(p) for p in outs], out=str(tmp_path / "cmp.md")))
    assert "| | qwen | gemma |" in text and "| Moment explanation passes · median time | 0/4 · " in text


def _args(mid, tmp_path, label="m"):
    return argparse.Namespace(
        match_id=mid, player=None, label=label, langs="en", repeat=1,
        base_url=None, model=None, sampling=None, out=str(tmp_path / f"{label}.json"),
    )


def test_run_restores_stored_texts_and_removes_picks_when_there_were_none(analysed, tmp_path, monkeypatch):
    mid, pid = analysed
    before = repo.analysis.moments(mid, pid)
    stored = MomentExplanation(target=before[0].id, lang="en", text="Stored text.", source="template")
    repo.analysis.save_explanation(mid, pid, stored)
    assert len(before) > 1
    picked = [before[-1].model_copy(update={"id": "m1", "source": "agent"})]

    async def model_picks(self, match_id, player_id):  # what the select_moments tool stores
        repo.analysis.replace_moments(match_id, player_id, picked)
        return SelectionOutcome(picked, "agent")

    monkeypatch.setattr(CoachJobs, "select_moments", model_picks)
    compare_models.run(_args(mid, tmp_path), llm=FakeModel(["no"] * 200, model="m"))
    assert repo.analysis.moments(mid, pid) == before
    assert repo.analysis.explanation(mid, pid, stored.target, "en") == stored

    repo.analysis.replace_moments(mid, pid, [])
    compare_models.run(_args(mid, tmp_path), llm=FakeModel(["no"] * 200, model="m"))
    assert repo.analysis.moments(mid, pid) == []


def test_report_lists_every_repeat_and_true_median(tmp_path):
    def answer(text, verified, latency):
        return {"kind": "explain", "target": "m1", "lang": "pl", "text": text, "verified": verified, "repaired": False,
                "autocited": False, "errors": [] if verified else ["language"], "latencyS": latency,
                "maxStepsHit": False, "toolCalls": 0, "toolErrors": 0}

    rows = [answer("Pierwszy.", True, 1.0), answer("Второй.", False, 2.0), answer("Trzeci.", True, 3.0), answer("Czwarty.", True, 4.0)]
    selection = {"verified": True, "latencyS": 1.0}
    assert compare_models.summarise([selection], rows)["byKind"]["explain"]["medianS"] == 2.5
    result = {"label": "qwen", "matchId": "m", "playerId": "p", "sampling": "qwen3", "answers": rows, "selection": selection}
    path = tmp_path / "qwen.json"
    path.write_text(json.dumps(result), encoding="utf-8")
    text = compare_models.report(argparse.Namespace(results=[str(path)], out=str(tmp_path / "cmp.md")))
    assert "Второй." in text and "(repeat 2) (fallback: language)" in text and "Czwarty." in text


def test_baseline_needs_no_model_and_blind_sheet_scores_back(analysed, tmp_path):
    mid, pid = analysed
    before = repo.analysis.moments(mid, pid)
    baseline = compare_models.run(argparse.Namespace(**{**vars(_args(mid, tmp_path, "no-model")), "baseline": True, "langs": "en,pl"}))
    model = compare_models.run(argparse.Namespace(**{**vars(_args(mid, tmp_path, "qwen")), "langs": "en,pl"}), llm=FakeModel(["no"] * 200, model="qwen"))
    assert repo.analysis.moments(mid, pid) == before

    result = json.loads(baseline.read_text(encoding="utf-8"))
    assert result["baseline"] and result["selection"]["source"] == "ranker"
    assert {a["source"] for a in result["answers"]} == {"template"}
    explain = next(a for a in result["answers"] if a["kind"] == "explain")
    assert explain["evidence"] and explain["evidence"][0].startswith(before[0].finding_ids[0] + ": ")

    paths = [str(baseline), str(model)]
    text = compare_models.report(argparse.Namespace(results=paths, out=str(tmp_path / "cmp.md")))
    assert "| | no-model | qwen |" in text and "| Moment explanation passes · median time | – |" in text and "(template)" in text

    sheet = compare_models.blind(argparse.Namespace(results=paths, out_dir=str(tmp_path), items=4, seed=1))
    key = json.loads((tmp_path / "blind-key.json").read_text(encoding="utf-8"))
    raw = sheet.read_text(encoding="utf-8-sig")
    assert "no-model" not in raw and "qwen" not in raw  # labels only in the key
    assert sorted(v["label"] for v in key.values()).count("qwen") == 4  # same questions for both models

    import csv

    def fill(name, delimiter, mark):  # a rater's copy, saved the way their Excel would
        rows = list(csv.DictReader(sheet.open(encoding="utf-8-sig")))
        out = tmp_path / f"{name}.csv"
        with out.open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]), delimiter=delimiter)
            w.writeheader()
            for r in rows:
                w.writerow({**r, "correct": mark(r), "useful": "tak", "natural": ""})
        return str(out)

    a = fill("pawel", ",", lambda r: "y" if key[r["id"]]["label"] == "no-model" else "n")
    b = fill("aleks", ";", lambda r: "y")
    scores = compare_models.ratings(argparse.Namespace(sheets=[a, b], key=str(tmp_path / "blind-key.json"), out=None))
    assert "| correct | 8/8 | 4/8 |" in scores and "| useful | 8/8 | 8/8 |" in scores and "| natural | – | – |" in scores
    assert "correct: 4/8 the same, Cohen's kappa 0.0" in scores and "useful: 8/8 the same, Cohen's kappa 1.0" in scores


def test_kappa():
    assert compare_models._kappa([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0
    assert compare_models._kappa([1, 0, 1, 0], [0, 1, 0, 1]) == -1.0
    assert compare_models._kappa([], []) is None


def test_runner_plan_skips_missing_files_and_keeps_the_baseline(tmp_path):
    from eval import run_comparison

    (tmp_path / "a.gguf").write_bytes(b"")
    models = [{"label": "no-model", "file": None}, {"label": "a", "file": "a.gguf"}, {"label": "b", "file": "b.gguf"}]
    assert [(m["label"], s) for m, _, s in run_comparison.plan(models, None, tmp_path)] == [("no-model", "run"), ("a", "run"), ("b", "missing")]
    assert [m["label"] for m, _, _ in run_comparison.plan(models, {"b"}, tmp_path)] == ["b"]
    labels = [m["label"] for m in json.loads(run_comparison.MODELS_FILE.read_text(encoding="utf-8"))["models"]]
    assert labels[0] == "no-model" and len(labels) == len(set(labels))


def test_every_app_job_runs_and_nothing_is_stored(analysed, tmp_path):
    mid, pid = analysed
    texts = repo.analysis.explanations(mid, pid)
    args = argparse.Namespace(**{**vars(_args(mid, tmp_path, "no-model")), "baseline": True, "player_jobs": True})
    result = json.loads(compare_models.run(args).read_text(encoding="utf-8"))
    kinds = {a["kind"] for a in result["answers"]}
    assert {"explain", "summary", "wrapup", "ask", "across", "howto", "starter", "plan"} <= kinds
    assert repo.analysis.explanations(mid, pid) == texts
    text = compare_models.report(argparse.Namespace(results=[str(tmp_path / "no-model.json")], out=str(tmp_path / "cmp.md")))
    assert "| Practice plan passes · median time | – |" in text and "| Coach page question passes · median time | – |" in text


def test_ratings_read_an_excel_workbook_without_openpyxl(tmp_path):
    import zipfile

    m = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    r = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    book = tmp_path / "blind-pawel.xlsx"
    with zipfile.ZipFile(book, "w") as z:  # the parts Excel writes: the Rate sheet second, shared and inline strings
        z.writestr("xl/workbook.xml", f'<workbook {m} {r}><sheets><sheet name="How to rate" sheetId="1" r:id="rId1"/>'
                                      f'<sheet name="Rate" sheetId="2" r:id="rId2"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Target="/xl/worksheets/sheet2.xml"/></Relationships>')
        z.writestr("xl/sharedStrings.xml", f'<sst {m}><si><t>ID</t></si><si><t>Correct?</t></si><si><t>Useful?</t></si><si><t>y</t></si></sst>')
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet {m}><sheetData/></worksheet>')
        z.writestr("xl/worksheets/sheet2.xml", f'<worksheet {m}><sheetData>'
                   '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="G1" t="s"><v>1</v></c><c r="H1" t="s"><v>2</v></c></row>'
                   '<row r="2"><c r="A2" t="inlineStr"><is><t>B001</t></is></c><c r="G2" t="s"><v>3</v></c><c r="H2" t="inlineStr"><is><t>nie</t></is></c></row>'
                   '<row r="3"><c r="A3" t="inlineStr"><is><t>B002</t></is></c></row>'
                   '</sheetData></worksheet>')
    assert compare_models._read_sheet(str(book)) == {"B001": {"correct": 1, "useful": 0}}
