"""The API as /docs shows it, kept in apps/api/openapi.json so every API change shows in review.

After an intended change, rewrite the file and review its diff (PowerShell, from apps/api):
    $env:RR_WRITE_OPENAPI = "1"; pytest tests/test_openapi.py; Remove-Item Env:RR_WRITE_OPENAPI
"""

import json
import os
from pathlib import Path

from app.api.docs import TAGS
from app.main import app

SNAPSHOT = Path(__file__).resolve().parents[1] / "openapi.json"


def test_openapi_matches_the_snapshot():
    current = json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n"
    if os.environ.get("RR_WRITE_OPENAPI"):
        SNAPSHOT.write_text(current, encoding="utf-8", newline="\n")
    assert SNAPSHOT.read_text(encoding="utf-8") == current, "The API changed; see this file's docstring to update openapi.json"


def test_every_operation_has_one_known_tag_and_its_own_id():
    names = {t["name"] for t in TAGS}
    ops = [op for item in app.openapi()["paths"].values() for op in item.values()]
    assert all(len(op["tags"]) == 1 and op["tags"][0] in names for op in ops)
    ids = [op["operationId"] for op in ops]
    assert len(ids) == len(set(ids))
