import json
from types import SimpleNamespace

import pytest

from app.models.contracts import SelectedMoment
from app.processing.moment_clips import moment_window
from app.processing.video_clips import validate_recorded_media


def moment(t0=4.0, t1=10.0):
    return SelectedMoment(id='m1', round=1, t0=t0, t1=t1, findingIds=['F1'], kind='mistake', pickedBecause='Review evidence')


def test_recording_never_rounds_up_past_round_end():
    start, end = moment_window(moment(), 10.04)
    assert start >= 0 and end == 10.04


def test_recording_shows_the_post_round_tail_but_the_final_round_has_none(monkeypatch):
    from app.core.config import settings
    from app.processing.time_utils import post_round_tail

    monkeypatch.setattr(settings, 'csdm_moment_pad_after', 3.0)
    assert moment_window(moment(4.0, 9.0), 10.0, tail=3.0)[1] == 12.0
    assert moment_window(moment(4.0, 10.0), 10.0, tail=3.0)[1] == 13.0
    with pytest.raises(ValueError):  # a moment must still start inside the round
        moment_window(moment(11.0, 12.0), 10.0, tail=3.0)
    assert post_round_tail(1000, 1000 + 20 * 64, 64) == 3.0
    assert post_round_tail(1000, 1064, 64) == 1.0  # never past the next round's start
    assert post_round_tail(1000, None, 64) == 0.0  # final round: the demo may end at the round end


@pytest.mark.parametrize('t0,t1,duration', [(20, 21, 10), (2, 1, 10), (0, float('nan'), 10), (0, 1, 0)])
def test_invalid_recording_window_is_rejected(t0, t1, duration):
    with pytest.raises(ValueError):
        moment_window(moment(t0, t1), duration)


@pytest.mark.parametrize('streams,duration,exit_code', [([], 1, 0), ([{'codec_type': 'audio'}], 1, 0), ([{'codec_type': 'video', 'width': 1280, 'height': 720}], 0, 0), ([], 1, 1)])
def test_unreadable_or_audio_only_capture_cannot_be_ready(tmp_path, monkeypatch, streams, duration, exit_code):
    from app.processing import video_clips

    monkeypatch.setattr(video_clips.shutil, 'which', lambda _: 'ffprobe')
    monkeypatch.setattr(video_clips.subprocess, 'run', lambda *a, **kw: SimpleNamespace(returncode=exit_code, stdout=json.dumps({'streams': streams, 'format': {'duration': duration}})))
    with pytest.raises(RuntimeError, match='not a readable video'):
        validate_recorded_media(tmp_path / 'capture.mp4')


def test_recording_timeout_kills_the_whole_process_tree(monkeypatch):
    """subprocess.run killed only cmd.exe, then waited on the pipe csdm and CS2 hold (audit 22 Nov #12)."""
    import os
    import subprocess

    from app.processing import video_clips

    calls = []

    class Hung:
        pid = 4242

        def __init__(self, *args, **kwargs):
            pass

        def communicate(self, timeout=None):
            raise subprocess.TimeoutExpired('csdm', timeout)

        def kill(self):
            calls.append('kill')

    monkeypatch.setattr(video_clips.subprocess, 'Popen', Hung)
    monkeypatch.setattr(video_clips.subprocess, 'run', lambda cmd, **kw: calls.append(cmd))
    with pytest.raises(RuntimeError, match='timed out'):
        video_clips.run_csdm(['csdm', 'video', 'match.dem'], timeout=1)
    assert calls == ([['taskkill', '/PID', '4242', '/T', '/F']] if os.name == 'nt' else ['kill'])
