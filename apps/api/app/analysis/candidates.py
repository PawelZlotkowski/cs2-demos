"""Label-tool candidates: moments no detector reports, shown so a person can judge them.

Not detectors. They are never registered in ``DETECTORS``, never reach Studio
or the coach, and never rank (severity 0). The clip labeller adds them to a
snapshot so labels can say what the detectors miss and where a limit belongs.

- ``candidate.unflagged_death``: the player died to an enemy and no ``mistake``
  finding lies within ``SAME_MOMENT_S`` of the death. Evidence is how the death
  happened, from the full-rate window before the kill: the angle between the
  player's view and the killer 1 s and 0.5 s earlier, and the player's average
  speed over the last second. The angle is measured through walls too, so it
  is not proof the killer was visible. Since 1 Dec 2026 (from Aleksander's
  30 Nov reviews, where the reasons he gave were these): the killer's speed,
  the distance moved in the window, the nearest living teammate, the time since
  the player's own kill and whether they held the bomb. Skipped when the player was the last
  alive against ``HOPELESS_ENEMIES`` or more (owner rule: not their mistake).
  A death that does have a ``mistake`` finding gets the same numbers added to
  that finding's evidence instead, so the label queue can pick a death by how
  it happened whichever detector flagged it. Label tool only: Studio never
  runs this module.
- ``candidate.revenge_kill``: the player killed a teammate's killer inside the
  5 s window, but too late or too far away to count as a trade kill.
"""

from __future__ import annotations

import math

from app.analysis.detectors.common import FindingDraft, was_traded, zone_of
from app.analysis.detectors.unused_utility import HOPELESS_ENEMIES
from app.analysis.match_data import UNITS_TO_M, Kill, MatchData, RoundData, distance
from app.analysis.trades import TRADE_KILL_RADIUS_M, TRADE_KILL_WINDOW_S, nearby_deaths

SAME_MOMENT_S = 1.0


def death_mechanics(match: MatchData, rd: RoundData, death: Kill) -> dict[str, float]:
    """How a death happened. Each number is left out when its source is missing.

    From events and 8 Hz positions: whether the death was traded, the nearest living
    teammate and the time since the player's own last kill. From the full-rate window before the kill: aim
    offset to the killer, both players' speed over the last second (who peeked
    whom), how far the player moved over the window, and whether they held the bomb.
    """
    pid = death.victim
    out: dict[str, float] = {"traded": was_traded(rd, pid, death.attacker, death.t)}
    alive = rd.alive_at(death.t)
    pos = death.victim_pos or rd.position_at(pid, death.t)
    near = [d for m in rd.teammates(pid) if m in alive and (d := distance(pos, rd.position_at(m, death.t))) is not None]
    if near:
        out["nearestTeammateM"] = round(min(near) * UNITS_TO_M, 1)
    own = [k.t for k in rd.kills if k.attacker == pid and k.victim in rd.enemies(pid) and k.t <= death.t]
    if own:
        out["sinceOwnKillS"] = round(death.t - max(own), 1)
    window = rd.window_for_kill(death)
    if not window:
        return out
    if pid in window.at_kill:
        out["carryingBomb"] = any("c4" in str(i).lower() for i in window.at_kill[pid].get("inventory") or [])
    if pid not in window.tracks or death.attacker not in window.tracks:
        return out
    v, k = window.tracks[pid], window.tracks[death.attacker]
    try:
        n = min(len(v["x"]), len(k["x"]))

        def offset(back_s: float) -> float:
            i = max(0, n - 1 - round(back_s * match.tick_rate))
            bearing = math.degrees(math.atan2(k["y"][i] - v["y"][i], k["x"][i] - v["x"][i]))
            return round(abs((v["yaw"][i] - bearing + 180) % 360 - 180), 1)

        last = range(max(0, n - match.tick_rate), n)

        def speed(track: dict[str, list[float]]) -> int:
            return round(sum(math.hypot(track["vx"][i], track["vy"][i]) for i in last) / len(last))

        out.update({
            "aimOffset1sDeg": offset(1.0),
            "aimOffset05sDeg": offset(0.5),
            "speedUps": speed(v),
            "killerSpeedUps": speed(k),
            "moved3sM": round(math.hypot(v["x"][-1] - v["x"][0], v["y"][-1] - v["y"][0]) * UNITS_TO_M, 1),
            "killerDistanceM": round(math.hypot(k["x"][-1] - v["x"][-1], k["y"][-1] - v["y"][-1]) * UNITS_TO_M, 1),
        })
    except (KeyError, IndexError, TypeError, ZeroDivisionError):
        pass  # a track with gaps: the death is still a candidate, without window mechanics
    return out


def detect(match: MatchData, round_no: int, player_id: str, found: list[FindingDraft]) -> list[FindingDraft]:
    """``found`` is what the detectors reported for this round and player; mistakes at the death gain its evidence."""
    rd = match.round(round_no)
    if rd is None:
        return []
    out: list[FindingDraft] = []
    death = rd.death_of(player_id)
    if death and death.attacker in rd.enemies(player_id):
        alive = rd.alive_at(death.t)
        mates = sum(p in alive for p in rd.teammates(player_id))
        enemies = sum(p in alive for p in rd.enemies(player_id))
        if mates or enemies < HOPELESS_ENEMIES:
            evidence = {**death_mechanics(match, rd, death), "teammatesAlive": mates, "enemiesAlive": enemies}
            flags = [d for d in found if d.kind == "mistake" and abs(d.t - death.t) <= SAME_MOMENT_S]
            for d in flags:  # the detector's own numbers win
                d.evidence = {**evidence, **d.evidence}
            if not flags:
                out.append(FindingDraft(
                    detector="candidate", kind="context", round=round_no, t=death.t, tick=death.tick, player_id=player_id,
                    template="candidate.unflagged_death", severity=0.0,
                    evidence={"killerName": match.name(death.attacker), "weapon": death.weapon, **evidence},
                    other_ids=[death.attacker],
                    zone=zone_of(match, death.victim_pos or rd.position_at(player_id, death.t)),
                ))
    revenge = {}  # one candidate per kill: the teammate death it answers fastest
    for event in nearby_deaths(rd, player_id, radius_m=math.inf):
        k = event.response
        if event.outcome == "traded" and k is not None and not (
                event.observed_s <= TRADE_KILL_WINDOW_S + 1e-9 and event.distance_m <= TRADE_KILL_RADIUS_M + 1e-9):
            if k.tick not in revenge or event.observed_s < revenge[k.tick].observed_s:
                revenge[k.tick] = event
    for event in revenge.values():
        k = event.response
        out.append(FindingDraft(
            detector="candidate", kind="context", round=round_no, t=k.t, tick=k.tick, player_id=player_id,
            template="candidate.revenge_kill", severity=0.0,
            evidence={"tradeTimeS": round(event.observed_s, 1), "tradedName": match.name(event.death.victim),
                      "victimName": match.name(k.victim), "teammateDistanceM": round(event.distance_m, 2)},
            other_ids=[k.victim, event.death.victim], zone=zone_of(match, k.attacker_pos), span=(event.death.t, k.t),
        ))
    return out
