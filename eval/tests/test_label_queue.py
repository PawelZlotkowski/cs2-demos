"""Label queue: picks across prepared players, queue-only batches and reason tags."""
from test_annotation import client, store, DEMO, PLAYER, HEADERS
from test_annotation_batches import BASE, batch, items, ready
from app.annotation.queue import pick
from app.annotation.store import encode


def finding(number, template, rnd=1, t=5., severity=.5, **evidence):
    return {'id': f'F{number}', 'round': rnd, 't': t, 'detector': template.split('.')[0], 'template': template,
            'severity': severity, 'evidence': evidence}


def test_picks_take_both_ends_and_the_middle_from_different_matches():
    kills = 'good_plays.multi_kill'
    picks = pick({('a', 'p'): [finding(1, kills, spanS=1), finding(2, kills, spanS=20)],
                  ('b', 'p'): [finding(3, kills, spanS=45), finding(4, kills, spanS=10)],
                  ('c', 'p'): [finding(5, kills, spanS=12)]})
    assert picks == {('b', 'p'): {'F3': f'{kills}: kills spread far apart'},
                     ('a', 'p'): {'F1': f'{kills}: tight burst of kills'},
                     ('c', 'p'): {'F5': f'{kills}: typical spread of kills'}}
    # The exact low end is in a match already used; the next one up is taken from another match instead
    picks = pick({('a', 'p'): [finding(1, 'dry_peek', severity=.9), finding(2, 'dry_peek', severity=.8), finding(4, 'dry_peek', severity=.1)],
                  ('b', 'p'): [finding(3, 'dry_peek', severity=.2)]})
    assert picks[('b', 'p')] == {'F3': 'dry_peek: low severity'} and 'F4' not in picks[('a', 'p')]


def test_revenge_kills_are_picked_where_they_test_a_limit():
    revenge = 'candidate.revenge_kill'
    rows = [(1, 2.5, 15.5), (2, 1.5, 25.2), (3, 3.1, 9.0), (4, 4.4, 2.9), (5, 4.2, 21.8), (6, 2.0, 20.0)]
    picks = pick({('a', 'p'): [finding(n, revenge, tradeTimeS=s, teammateDistanceM=m) for n, s, m in rows]})[('a', 'p')]
    assert picks == {'F1': f'{revenge}: fast but far: tests the distance limit', 'F2': f'{revenge}: fast but far: tests the distance limit',
                     'F3': f'{revenge}: close but slow: tests the time limit', 'F4': f'{revenge}: close but slow: tests the time limit'}


def test_three_kinds_of_death_are_picked_on_purpose():
    death = 'candidate.unflagged_death'
    far = dict(teammatesAlive=2, nearestTeammateM=30., traded=0)  # a saved finding stores true/false as 1/0
    run = dict(speedUps=160, killerSpeedUps=80, **far)
    rows = [  # aim offsets place F6, F8 and F7 at the two ends and the middle, so the usual spread takes those
        finding(1, death, rnd=1, aimOffset1sDeg=100., speedUps=230, killerSpeedUps=10, teammatesAlive=3, nearestTeammateM=5., traded=0),
        finding(2, death, rnd=2, aimOffset1sDeg=90., **run),
        finding(3, death, rnd=3, aimOffset1sDeg=80., speedUps=20, killerSpeedUps=150, carryingBomb=1, **far),
        finding(4, death, rnd=4, aimOffset1sDeg=40., **{**run, 'traded': 1}),
        finding(5, death, rnd=5, aimOffset1sDeg=30., speedUps=20, killerSpeedUps=150, carryingBomb=1, sinceOwnKillS=1., **far),
        finding(6, death, rnd=6, aimOffset1sDeg=170.), finding(7, death, rnd=7, aimOffset1sDeg=50.), finding(8, death, rnd=8, aimOffset1sDeg=1.)]
    assert pick({('a', 'p'): rows})[('a', 'p')] == {
        'F6': f'{death}: crosshair far from the killer 1 s before', 'F8': f'{death}: crosshair already on the killer',
        'F7': f'{death}: typical crosshair offset', 'F1': f'{death}: ran at full speed into an enemy standing still',
        'F2': f'{death}: ran into a waiting enemy with no teammate near', 'F3': f'{death}: bomb carrier died with no teammate near'}
    # A death two detectors flag is one pick, named after the first; the severity spread takes the other six rows
    rows = [finding(base + i, kind, rnd=base + i, severity=s) for kind, base in (('dry_peek', 10), ('unused_utility', 20))
            for i, s in ((0, .9), (2, .3), (3, .1))]
    rows += [finding(11, 'dry_peek', rnd=2, severity=.8, **run), finding(21, 'unused_utility', rnd=2, severity=.8, **run)]
    picks = pick({('a', 'p'): rows})[('a', 'p')]
    assert len(picks) == 7 and picks['F11'] == 'dry_peek: ran into a waiting enemy with no teammate near'


def with_research_findings(store):
    snapshot = store.snapshot(DEMO, PLAYER)
    snapshot['findings'] += [finding(2, 'dry_peek', rnd=2, t=3.), finding(3, 'candidate.unflagged_death', rnd=2, t=3.5, aimOffset1sDeg=40.)]
    with store.connect() as con:
        con.execute('UPDATE snapshots SET payload=?', (encode(snapshot),))


def test_queue_batch_records_only_picked_clips_and_everyday_batch_stays_on_delivery_detectors(client, store):
    with_research_findings(store)
    everyday = batch(client, before=1, after=1)
    assert everyday['total'] == 1 and not everyday['queue']  # inactive detectors and candidates are not recorded
    preview = client.get('/api/label-queue').json()
    assert (preview['picks'], preview['types'], preview['players'], preview['stale'], preview['batches']) == (3, 3, 1, 0, [])
    assert [(i['round'], i['why']) for i in preview['items']] == [
        (2, 'candidate.unflagged_death: crosshair far from the killer 1 s before'), (2, 'dry_peek: high severity'),
        (1, 'untraded_death: high severity')]
    made = client.post('/api/label-queue', headers=HEADERS, json={'before': 1, 'after': 1}).json()
    again = client.post('/api/label-queue', headers=HEADERS, json={'before': 1, 'after': 1}).json()
    assert len(made['batches']) == 1 and again['batches'] == made['batches'] != [everyday['id']]
    selected = client.get(BASE + '?labeller=qa').json()
    assert selected['id'] == made['batches'][0] and selected['queue'] and selected['total'] == 2 and not selected['paused']
    clips = items(client, selected['id'])
    assert [c['reviewKey'] for c in clips] == ['F1', 'F2+F3']  # the same moment stays one clip
    assert clips[1]['queue'] == ['dry_peek: high severity', 'candidate.unflagged_death: crosshair far from the killer 1 s before']
    # An everyday batch pauses the queue batch; asking for the queue again resumes it
    assert batch(client, before=1, after=1)['id'] == everyday['id']
    client.post('/api/label-queue', headers=HEADERS, json={'before': 1, 'after': 1})
    assert not client.get(BASE + '?labeller=qa').json()['paused']


def test_players_on_older_rules_are_left_out(client, store):
    snapshot = store.snapshot(DEMO, PLAYER)
    snapshot['version'] = {**snapshot['version'], 'code': 'older'}
    with store.connect() as con:
        con.execute('UPDATE snapshots SET payload=?', (encode(snapshot),))
    preview = client.get('/api/label-queue').json()
    assert (preview['picks'], preview['stale']) == (0, 1)
    assert client.post('/api/label-queue', headers=HEADERS, json={}).json()['batches'] == []


def test_reason_tags_are_saved_with_the_clip_label(client, store):
    identity = batch(client, before=1, after=1)['id']
    clip = items(client, identity)[0]['id']
    ready(store, clip)
    url = f'/api/clip-batches/{identity}/clips/{clip}/label?labeller=qa'
    saved = client.put(url, headers=HEADERS, json={'notes': 'wide swing', 'reasons': ['position', 'crosshair_placement', 'position']})
    assert saved.status_code == 200 and saved.json()['reasons'] == ['crosshair_placement', 'position']
    revision = saved.json()['revision']
    assert client.put(url, headers=HEADERS, json={'previousRevision': revision, 'reasons': ['luck']}).status_code == 422
    unusable = {'previousRevision': revision, 'footageStatus': 'unplayable', 'notes': 'black screen', 'reasons': ['aim']}
    assert client.put(url, headers=HEADERS, json=unusable).status_code == 422
