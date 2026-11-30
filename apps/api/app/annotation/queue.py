"""The label queue: which clips teach each finding type the most.

Labelling every finding of every match mostly repeats what is already known.
The queue takes a few clips per finding type across all prepared players: the
two ends and the middle of the number the type is judged on, and the cases
sitting on a limit. It is recomputed from the current snapshots, so preparing
another player can change it.
"""
from __future__ import annotations

from collections import defaultdict

from app.analysis.trades import TRADE_KILL_RADIUS_M, TRADE_KILL_WINDOW_S

# type -> (evidence number to spread on, why for the high end / low end / middle)
SPREAD = {
    'candidate.unflagged_death': ('aimOffset1sDeg', ('crosshair far from the killer 1 s before', 'crosshair already on the killer', 'typical crosshair offset')),
    'good_plays.multi_kill': ('spanS', ('kills spread far apart', 'tight burst of kills', 'typical spread of kills')),
    'good_plays.trade_kill': ('tradeTimeS', ('slow trade inside the rule', 'fast trade', 'typical trade')),
    'good_plays.utility_damage': ('utilityDamage', ('most grenade damage', 'least grenade damage', 'typical grenade damage')),
    'opening_duel.won': ('distanceM', ('long-range duel', 'close-range duel', 'mid-range duel')),
    'opening_duel.lost': ('distanceM', ('long-range duel', 'close-range duel', 'mid-range duel')),
    'team_flash': ('damageWhileBlind', ('teammate hit while blind, or the longest blind', 'short blind', 'typical blind')),
}
DEFAULT = ('severity', ('high severity', 'low severity', 'middle severity'))
PER_TYPE = 3
NEARBY_RANKS = 4  # how far from the exact end a pick may move to use another match


def kind_of(finding):
    return finding.get('template') or finding['detector']


def number(finding, name):
    value = finding.get('evidence', {}).get(name, finding.get(name))
    if name == 'damageWhileBlind':  # a costly flash first, then the longest blind
        return (value or 0, finding.get('evidence', {}).get('longestBlindS') or 0)
    return (value or 0, 0)


def spread(rows, name, reasons):
    rows = sorted(rows, key=lambda r: (number(r[1], name), r[0], r[1]['id']), reverse=True)
    picks, used = [], set()
    for index, why in zip((0, len(rows) - 1, len(rows) // 2), reasons):
        free = [i for i in sorted(range(len(rows)), key=lambda i: abs(i - index))[:NEARBY_RANKS]
                if all(rows[i] is not p for p, _ in picks)]
        best = next((i for i in free if rows[i][0] not in used), free[0] if free else None)
        if best is not None and len(picks) < PER_TYPE:
            picks.append((rows[best], why))
            used.add(rows[best][0])
    return picks


def limits(rows):
    """Revenge kills just outside the trade-kill rule: each pins one limit."""
    def at(row, name):
        return row[1]['evidence'].get(name) or 0
    far = sorted((r for r in rows if at(r, 'teammateDistanceM') > TRADE_KILL_RADIUS_M and at(r, 'tradeTimeS') <= TRADE_KILL_WINDOW_S),
                 key=lambda r: (at(r, 'teammateDistanceM'), r[0], r[1]['id']))
    slow = sorted((r for r in rows if at(r, 'teammateDistanceM') <= TRADE_KILL_RADIUS_M),
                  key=lambda r: (at(r, 'tradeTimeS'), r[0], r[1]['id']))
    picks = [(r, 'fast but far: tests the distance limit') for r in far[:1] + far[-1:]]
    picks += [(r, 'close but slow: tests the time limit') for r in slow[:1] + slow[-1:]]
    return [p for i, p in enumerate(picks) if all(p[0] is not q[0] for q in picks[:i])]


def pick(snapshots):
    """``{(demo, player): findings}`` -> ``{(demo, player): {finding id: why it was picked}}``."""
    by_type = defaultdict(list)
    for key, findings in snapshots.items():
        for finding in findings:
            by_type[kind_of(finding)].append((key, finding))
    out = defaultdict(dict)
    for kind, rows in sorted(by_type.items()):
        chosen = limits(rows) if kind == 'candidate.revenge_kill' else spread(rows, *SPREAD.get(kind, DEFAULT))
        for (key, finding), why in chosen:
            out[key][finding['id']] = f'{kind}: {why}'
    return dict(out)
