"""D5 Team flash / self flash.

Signal: a flash thrown by the player blinded a teammate or the player for more
than ``MIN_BLIND_S``. One finding per flash (blinds on the same tick).
Blinds on players who are already dead are ignored.

Kind: ``mistake`` only when the flash cost something, that is an enemy hit a
blinded teammate (or the blinded player) before the blind wore off, or
``COSTLY_TEAMMATES`` or more teammates were blinded. Otherwise ``context``: it
happened, but it does not lead a moment as a mistake. The owner's reviews
(30 Nov 2026, Ancient train match) rejected both flags of this detector: one
teammate blinded for 2 s and 4 s, nobody hit, in a quick flash entry and a
called flash. Voice calls are not in a demo; damage taken while blind is.

Severity = 0.3 + 0.15 per teammate blinded + 0.2 * min(1, longest blind / 3 s),
minus 0.15 when the same flash blinded at least as many enemies. The longest
blind is the teammates' when any were hit, otherwise the player's own.

Known false positives: planned "pop" flashes where the teammate turns away late.
"""

from __future__ import annotations

from collections import defaultdict

from app.analysis.detectors.common import FindingDraft, clamp, zone_of
from app.analysis.match_data import Blind, MatchData

MIN_BLIND_S = 1.0
COSTLY_TEAMMATES = 2  # guess to tune: no review yet of a flash that blinded several teammates


def detect(match: MatchData, round_no: int, player_id: str) -> list[FindingDraft]:
    rd = match.round(round_no)
    if rd is None:
        return []
    by_tick: dict[int, list[Blind]] = defaultdict(list)
    for b in rd.blinds:
        if b.attacker == player_id:
            by_tick[b.tick].append(b)
    mates = set(rd.teammates(player_id))
    enemies = set(rd.enemies(player_id))
    drafts: list[FindingDraft] = []
    for tick, blinds in sorted(by_tick.items()):
        # Dead players still get blind events while spectating
        blinds = [b for b in blinds if b.duration > MIN_BLIND_S and b.victim in rd.alive_at(b.t)]
        friendly = [b for b in blinds if b.victim in mates or b.victim == player_id]
        if not friendly:
            continue
        mates_hit = [b for b in friendly if b.victim in mates]
        self_hit = any(b.victim == player_id for b in friendly)
        enemies_hit = [b for b in blinds if b.victim in enemies]
        longest = max(b.duration for b in mates_hit or friendly)
        severity = 0.3 + 0.15 * len(mates_hit) + 0.2 * min(1.0, longest / 3.0)
        if len(enemies_hit) >= len(friendly):
            severity -= 0.15
        hurt = sum(h.damage for b in friendly for h in rd.hurts
                   if h.victim == b.victim and h.attacker in enemies and b.t <= h.t <= b.t + b.duration)
        # The flash's detonation is the nearest own flash at or before the blind
        flash = max(
            (g for g in rd.grenades if g.type == "flash" and g.thrower == player_id and g.tick <= tick),
            key=lambda g: g.tick,
            default=None,
        )
        drafts.append(
            FindingDraft(
                detector="team_flash",
                kind="mistake" if hurt or len(mates_hit) >= COSTLY_TEAMMATES else "context",
                round=round_no,
                t=friendly[0].t,
                tick=tick,
                player_id=player_id,
                template="team_flash.self" if self_hit and not mates_hit else "team_flash",
                severity=round(clamp(severity), 3),
                evidence={
                    "teammatesBlinded": len(mates_hit),
                    "selfBlinded": 1 if self_hit else 0,
                    "enemiesBlinded": len(enemies_hit),
                    "longestBlindS": round(longest, 1),
                    "damageWhileBlind": hurt,
                },
                other_ids=[b.victim for b in mates_hit],
                zone=zone_of(match, flash.pos if flash else rd.position_at(player_id, friendly[0].t)),
            )
        )
    return drafts
