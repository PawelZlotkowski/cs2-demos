"""The setup screen's "Started T / Started CT" groups use each player's side in round 1,
not the end-of-demo side that demoparser2's player info reports after the half-time swap."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from app.processing import parse_demo
from app.processing.decompress import decompress_demo

T, CT = 2, 3
HALF_TIME = 5000  # sides swap here
REAL_DEMO = Path(__file__).resolve().parents[3] / "demos" / "1-07a052a0-0fe4-4dc8-9e02-3daa3d48eb95-1-1.dem.zst"


class HalfSwapParser:
    """Warm-up, a knife round (alice on T), then alice starts CT and swaps to T at half-time.
    carol is reconnecting at round 1's start and is back for round 2."""

    def __init__(self, path):
        pass

    def parse_header(self):
        return {"map_name": "de_anubis"}

    def parse_player_info(self):  # end-of-demo sides
        return pd.DataFrame(
            [
                {"steamid": 1, "name": "alice", "team_number": T},
                {"steamid": 2, "name": "bob", "team_number": CT},
                {"steamid": 3, "name": "carol", "team_number": CT},
            ]
        )

    def parse_events(self, names, other=None):
        return [
            ("round_end", pd.DataFrame({
                "tick": [100, 1000, 3000, 4000, 6000],
                "winner": [None, "CT", "T", "CT", "T"],
                "is_match_started": [False, True, True, True, True],
            })),
            ("round_freeze_end", pd.DataFrame({"tick": [50, 200, 1200, 3200, 5200]})),
            ("player_death", pd.DataFrame({"tick": [900, 2000], "weapon": ["knife", "ak47"]})),
            ("weapon_fire", pd.DataFrame({"tick": [800, 2000], "weapon": ["knife_t", "ak47"]})),
        ]

    def parse_ticks(self, props, ticks):
        def team(sid, tick):
            alice_side = T if tick < 1100 or tick >= HALF_TIME else CT
            return alice_side if sid == 1 else (CT if alice_side == T else T)

        return pd.DataFrame(
            [
                {"tick": t, "steamid": sid, "team_num": team(sid, t)}
                for t in ticks
                for sid in (1, 2, 3)
                if not (sid == 3 and t == 1200)
            ]
        )


def test_roster_reports_the_side_each_player_started_on(monkeypatch):
    monkeypatch.setattr(parse_demo, "DemoParser", HalfSwapParser)
    map_name, players = parse_demo.inspect_demo_roster("any.dem")
    assert map_name == "de_anubis"
    # Not the knife round's side, not the end-of-demo side
    assert {p["name"]: p["team"] for p in players} == {"alice": "CT", "bob": "T", "carol": "T"}


@pytest.mark.skipif(not REAL_DEMO.exists(), reason="demos/ is not in CI")
def test_real_demo_lists_pawcio_under_started_ct(tmp_path):
    # 1 Dec bug: the other team planted in round 5 and pawcio_'s team defused, so he started CT
    dem = tmp_path / "anubis.dem"
    decompress_demo(REAL_DEMO, dem, max_output_bytes=2 * 1024**3)
    _, players = parse_demo.inspect_demo_roster(str(dem))
    started_ct = [p["name"] for p in players if p["team"] == "CT"]
    assert "pawcio_" in started_ct
    assert len(started_ct) == 5 and len(players) == 10  # the reconnecting player is on their team's side too
