"""Shared tick ↔ seconds conversion (must match apps/web)."""

from __future__ import annotations

DEFAULT_TICK_RATE = 64
SAMPLE_HZ = 8
# Players respawn mp_round_restart_delay after the round end (5 s in demo anc-072), so a recording
# can safely run 3 s past it to show the aftermath of the kill that ended the round.
POST_ROUND_TAIL_S = 3.0


def post_round_tail(end_tick: int, next_start_tick: int | None, tick_rate: int = DEFAULT_TICK_RATE) -> float:
    """Seconds a recording (never the radar) may run past the round end."""
    # shortcut: the demo's last tick is not stored, so the final round gets no tail; store it in parse_demo to add one.
    if next_start_tick is None:
        return 0.0
    return max(0.0, min(POST_ROUND_TAIL_S, (next_start_tick - end_tick) / tick_rate))


def tick_stride(tick_rate: int = DEFAULT_TICK_RATE, sample_hz: int = SAMPLE_HZ) -> int:
    return max(1, int(tick_rate // sample_hz))


def tick_to_seconds(tick: int, origin_tick: int, tick_rate: int = DEFAULT_TICK_RATE) -> float:
    return (tick - origin_tick) / float(tick_rate)


def seconds_to_tick(t_sec: float, origin_tick: int, tick_rate: int = DEFAULT_TICK_RATE) -> int:
    return int(round(origin_tick + t_sec * tick_rate))
