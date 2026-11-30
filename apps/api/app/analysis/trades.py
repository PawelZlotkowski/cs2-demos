"""Nearby teammate deaths from the selected player's perspective.

The owner requested a 5 m radius (20 November 2026). This is an eligibility
filter, not proof of visibility or a missed opportunity. Distances use the
project's world-unit conversion and all three axes. The existing 5 s response
window is a product convention, not a universal Counter-Strike rule.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from app.analysis.match_data import Kill, RoundData, UNITS_TO_M

TRADE_RADIUS_M = 5.0
TRADE_WINDOW_S = 5.0
# Praising a trade kill is stricter than excusing a death (owner's own clip
# reviews, 30 Nov 2026, Ancient train match). Both values are guesses to tune:
# a revenge kill 4.7-5 s later was "too long after ... to be considered a trade
# kill" (1.9 s drew no complaint), so the strict end of the 3-5 s convention;
# 25.5 m apart was "too far from each other", 6.5 m was not questioned.
TRADE_KILL_WINDOW_S = 3.0
TRADE_KILL_RADIUS_M = 15.0
MAX_POSITION_AGE_S = 0.25  # Two 8 Hz intervals; stale/missing data abstains.


@dataclass(frozen=True)
class NearbyDeath:
    death: Kill
    distance_m: float
    response: Kill | None
    observed_s: float
    outcome: str


def nearby_deaths(rd: RoundData, player_id: str, radius_m: float = TRADE_RADIUS_M) -> list[NearbyDeath]:
    side = rd.sides.get(player_id)
    if side not in ("T", "CT"):
        return []
    mates = set(rd.teammates(player_id))
    enemies = {p for p, s in rd.sides.items() if s in ("T", "CT") and s != side}
    own_death = rd.death_of(player_id)
    out = []
    seen = set()
    kills = sorted(rd.kills, key=lambda k: k.tick)
    for death in kills:
        key = (death.tick, death.victim, death.attacker)
        if key in seen or death.victim not in mates or death.attacker not in enemies:
            continue
        seen.add(key)
        if death.t < 0 or death.t >= rd.duration or (own_death and own_death.t <= death.t):
            continue
        frame = rd.frame_at(death.t)
        if frame is None or not 0 <= death.t - frame.t <= MAX_POSITION_AGE_S:
            continue
        player = frame.players.get(player_id)
        mate = frame.players.get(death.victim)
        victim_pos = death.victim_pos or (mate[:3] if mate else None)
        if not player or not player[4] or victim_pos is None:
            continue
        separation = math.dist(player[:3], victim_pos) * UNITS_TO_M
        if not math.isfinite(separation) or separation > radius_m + 1e-9:
            continue
        deadline = min(death.t + TRADE_WINDOW_S, rd.duration)
        response = next((k for k in kills if k.victim == death.attacker
                         and death.t < k.t <= deadline), None)
        observed = deadline - death.t
        if response:
            observed = response.t - death.t
            outcome = ("traded" if response.attacker == player_id else
                       "traded_by_teammate" if response.attacker in mates else "killer_unavailable")
        elif own_death and own_death.t <= deadline:
            observed = own_death.t - death.t
            outcome = "player_died"
        else:
            # Comparing a subtraction to 5 can turn a complete window into
            # 4.999999999999998 (observed on an Ancient cached round).
            outcome = "not_traded" if death.t + TRADE_WINDOW_S <= rd.duration else "window_incomplete"
        out.append(NearbyDeath(death, separation, response, observed, outcome))
    return out


def successful_trades(rd: RoundData, player_id: str) -> list[NearbyDeath]:
    """One positive finding/count per revenge kill, even after a multi-kill.

    A revenge kill is a trade kill only when it is quick and the two players
    were playing together: within ``TRADE_KILL_WINDOW_S`` and
    ``TRADE_KILL_RADIUS_M``. Aleksander's reviews (24 Nov 2026) praised revenge
    kills up to 4.9 s later and 6 to 30 m away; the owner's reviews (30 Nov
    2026) rejected those as trade kills, and the owner's definition is used.
    The 5 m radius still decides whether a missed trade was the player's to make.
    """
    out, seen = [], set()
    for event in nearby_deaths(rd, player_id, radius_m=TRADE_KILL_RADIUS_M):
        response = event.response
        if event.outcome == "traded" and response is not None and event.observed_s <= TRADE_KILL_WINDOW_S + 1e-9:
            key = (response.tick, response.victim)
            if key not in seen:
                seen.add(key)
                out.append(event)
    return out
