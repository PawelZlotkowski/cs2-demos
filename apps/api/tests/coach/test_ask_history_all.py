"""The Coach page's History tab: every saved question of the signed-in user, stale ones included."""

from __future__ import annotations

import json

from app.auth.store import users
from app.repositories.matches import repo

from tests.coach.test_accounts import people, auth_on  # noqa: F401  (fixtures)


def test_my_asks_lists_every_saved_row(people, monkeypatch):  # noqa: F811
    from app.coach.jobs import AskOutcome

    mid, pid, _admin, alice, bob, _lab = people

    class Jobs:
        async def ask_across(self, *args, **kwargs):
            return AskOutcome('You die early on A [M1:F1].', ['M1:F1'], 'agent')

        async def ask(self, *args, **kwargs):
            return AskOutcome('You were caught rotating [F1].', ['F1'], 'agent')

    monkeypatch.setattr('app.api.routes.pipeline_module.coach_jobs', lambda repo: Jobs())
    assert 'event: answer' in alice.post(f'/players/{pid}/ask', json={'question': 'Where do I die?'}).text
    assert 'event: answer' in alice.post(f'/matches/{mid}/players/{pid}/ask', json={'question': 'What happened?', 'round': 2}).text

    rows = alice.get('/users/me/asks').json()
    assert [r['question'] for r in rows] == ['What happened?', 'Where do I die?']  # newest first
    in_match, page = rows
    assert in_match['current'] and in_match['matchExists'] and in_match['map'] == repo.get(mid)['match']['map']
    assert in_match['round'] == 2
    assert page['current'] and page['matchId'] is None and page['matches'] == {'M1': mid}
    assert bob.get('/users/me/asks').json() == []

    # A changed finding makes both answers stale; they are still listed, without chip maps
    with repo.analysis._connect() as con:
        fid, raw = con.execute('SELECT finding_id,json FROM findings WHERE match_id=? AND player_id=? LIMIT 1', (mid, pid)).fetchone()
        value = json.loads(raw)
        value['summary'] = 'A different observation after reanalysis.'
        con.execute('UPDATE findings SET json=? WHERE match_id=? AND player_id=? AND finding_id=?', (json.dumps(value), mid, pid, fid))
    rows = alice.get('/users/me/asks').json()
    assert len(rows) == 2 and not any(r['current'] for r in rows)
    assert 'matches' not in rows[1]

    # A row whose match is gone is flagged and never current
    users().add_ask(in_match['userId'], 'gone-match', pid, 'Old one', 'An answer [F1].', ['F1'], 'agent', 'en', 'v', 3)
    gone = alice.get('/users/me/asks').json()[0]
    assert gone['matchId'] == 'gone-match' and gone['matchExists'] is False and gone['current'] is False
