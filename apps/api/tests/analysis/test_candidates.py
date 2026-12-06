from app.analysis import candidates
from app.analysis.detectors.common import FindingDraft
from app.analysis.run import to_finding
from tests.analysis.builders import frames, kill, match, offset, round_, w, window


def _death_round(*, earlier=()):
    k = kill(20.0, "ct1", "t1", vpos=w("A site"))
    win = window(k, {})
    flat = [0.0] * 193
    # The player runs along +x looking along +y; the killer stands 400 units away on +x: 90 degrees off
    win.tracks = {"t1": {"x": flat, "y": flat, "vx": [250.0] * 193, "vy": flat, "yaw": [90.0] * 193, "pitch": flat},
                  "ct1": {"x": [400.0] * 193, "y": flat, "vx": flat, "vy": flat, "yaw": flat, "pitch": flat}}
    return round_(kills=[*earlier, k], kill_windows=[win])


def _draft(kind, t=20.0):
    return FindingDraft(detector="unused_utility", kind=kind, round=2, t=t, tick=int(t * 64), player_id="t1",
                        template="unused_utility", severity=0.5)


def test_death_without_a_mistake_finding_is_a_candidate_with_its_mechanics():
    m = match(_death_round())
    out = candidates.detect(m, 2, "t1", [_draft("context"), _draft("mistake", t=5.0)])
    assert [d.template for d in out] == ["candidate.unflagged_death"]
    d = out[0]
    assert (d.detector, d.kind, d.severity, d.zone) == ("candidate", "context", 0.0, "A site")
    assert d.evidence["aimOffset1sDeg"] == 90.0 and d.evidence["aimOffset05sDeg"] == 90.0
    assert d.evidence["speedUps"] == 250 and d.evidence["killerDistanceM"] == 10.2
    assert (d.evidence["teammatesAlive"], d.evidence["enemiesAlive"]) == (4, 5)
    assert "No detector flags this death" in to_finding(d, "F1").summary


def test_death_evidence_says_who_moved_who_was_near_and_what_the_player_held():
    spot = w("A site")
    rd = _death_round(earlier=[kill(18.0, "t1", "ct2")])
    win = rd.kill_windows[0]
    win.tracks["t1"]["x"] = [float(i) for i in range(193)]  # 192 units in the window
    win.tracks["ct1"]["vx"] = [100.0] * 193
    win.at_kill = {"t1": {"inventory": ["AK-47", "C4 Explosive"]}}
    rd.frames = frames({"t1": spot, "t2": offset(spot, 12), "t3": offset(spot, 30)})
    e = candidates.death_mechanics(match(rd), rd, rd.kills[-1])
    assert (e["killerSpeedUps"], e["moved3sM"], e["nearestTeammateM"]) == (100, 4.9, 12.0)
    assert (e["sinceOwnKillS"], e["carryingBomb"], e["traded"]) == (2.0, True, False)
    rd.kills.append(kill(21.0, "t2", "ct1"))
    assert candidates.death_mechanics(match(rd), rd, rd.kills[-2])["traded"] is True
    plain = _death_round()
    assert "sinceOwnKillS" not in candidates.death_mechanics(match(plain), plain, plain.kills[-1])


def test_flagged_or_hopeless_deaths_are_not_candidates():
    flag = _draft("mistake", t=20.6)
    flag.evidence = {"speedUps": 1}
    assert candidates.detect(match(_death_round()), 2, "t1", [flag]) == []
    # The flag carries the death's numbers so the label queue can still pick it; its own numbers win
    assert (flag.evidence["killerSpeedUps"], flag.evidence["traded"], flag.evidence["speedUps"]) == (0, False, 1)
    # Last alive against five: the owner's rule says this death is not the player's mistake
    alone = _death_round(earlier=[kill(5.0 + i, "ct2", p) for i, p in enumerate(["t2", "t3", "t4", "t5"])])
    assert candidates.detect(match(alone), 2, "t1", []) == []


def test_death_without_a_window_is_still_a_candidate():
    rd = round_(kills=[kill(20.0, "ct1", "t1", vpos=w("A site"))])
    d = candidates.detect(match(rd), 2, "t1", [])[0]
    assert "aimOffset1sDeg" not in d.evidence and "?" in to_finding(d, "F1").summary
    assert "carryingBomb" not in d.evidence and "nearestTeammateM" not in d.evidence


def _revenge(distance, response_t):
    origin = w("A site")
    positions = {"t1": origin, "t2": offset(origin, distance)}
    return round_(kills=[kill(20.0, "ct1", "t2", vpos=positions["t2"]), kill(response_t, "t1", "ct1")],
                  frames=frames(positions))


def test_revenge_kill_outside_the_trade_rule_is_a_candidate_once():
    # Owner's reviews, 30 Nov 2026: 4.7 s later and 25.5 m away were not trade kills
    for distance, t, expected in [(5, 24.7, 4.7), (25.5, 22.0, 2.0)]:
        out = candidates.detect(match(_revenge(distance, t)), 2, "t1", [])
        assert [d.template for d in out] == ["candidate.revenge_kill"]
        assert out[0].evidence["tradeTimeS"] == expected and out[0].evidence["teammateDistanceM"] == distance
        assert out[0].span == (20.0, t)
    assert candidates.detect(match(_revenge(5, 22.0)), 2, "t1", []) == []  # a real trade kill: good_plays reports it
    two = _revenge(5, 24.7)
    two.kills.insert(1, kill(21.0, "ct1", "t3", vpos=w("A site")))  # the same kill answers two deaths
    two.frames = frames({"t1": w("A site"), "t2": w("A site"), "t3": w("A site")})
    out = candidates.detect(match(two), 2, "t1", [])
    assert len(out) == 1 and out[0].evidence["tradeTimeS"] == 3.7 and out[0].evidence["tradedName"] == "T3"
