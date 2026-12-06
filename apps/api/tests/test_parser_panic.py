"""A demoparser2 panic must fail the match, not leave it stuck in `parsing` where the admin cannot recover it."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app
from app.processing import parse_demo
from app.processing.pipeline import pipeline
from app.repositories.analysis import AnalysisRepository
from app.repositories.matches import repo


class PanicException(BaseException):
    """Stands in for pyo3_runtime.PanicException, which is a BaseException and cannot be imported."""


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(repo, "analysis", AnalysisRepository(tmp_path / "matches.db"))
    monkeypatch.setattr(repo, "upload_dir", tmp_path / "uploads")
    monkeypatch.setattr(repo, "matches_dir", tmp_path / "matches")
    monkeypatch.setattr(settings, "work_dir", tmp_path / "work")
    monkeypatch.setattr(settings, "traces_dir", tmp_path / "traces")
    for d in ("uploads", "matches", "work"):
        (tmp_path / d).mkdir()
    monkeypatch.setattr(pipeline, "enqueue", lambda match_id: None)  # the test drives processing itself
    created: list[str] = []
    c = TestClient(app, base_url="http://testserver/v1")
    c.created = created
    yield c
    for match_id in created:
        repo.delete(match_id)


def test_parser_panic_fails_the_match_so_the_admin_can_reprocess_and_delete_it(client, monkeypatch):
    def panic(path):
        raise PanicException("called `Option::unwrap()` on a `None` value")

    monkeypatch.setattr(parse_demo, "DemoParser", panic)
    match_id = repo.create_upload("corrupt.dem", b"PBDEMS2\x00")["id"]
    client.created.append(match_id)

    pipeline._run_safe(match_id)  # the worker entry point: nothing may escape it
    record = repo.get(match_id)
    assert record["status"] == "failed"
    assert record["error"] == "Could not parse that CS2 demo."

    assert client.post(f"/admin/matches/{match_id}/reprocess").status_code == 202
    assert repo.get(match_id)["status"] == "uploaded"
    pipeline._run_safe(match_id)
    assert repo.get(match_id)["status"] == "failed"

    assert client.delete(f"/admin/matches/{match_id}").status_code == 204
    assert repo.get(match_id) is None


def test_interrupts_are_not_turned_into_parse_errors(monkeypatch):
    def interrupt(path):
        raise KeyboardInterrupt

    monkeypatch.setattr(parse_demo, "DemoParser", interrupt)
    with pytest.raises(KeyboardInterrupt):
        parse_demo.parse_demo_file("any.dem")
