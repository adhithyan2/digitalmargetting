"""Increment 24: Simulator Explore registry (all in one place)."""
from routes.lasak_increment23 import build_simulation_registry


def test_explore_registry_covers_everything_grouped():
    reg = build_simulation_registry()
    s, entries = reg['summary'], reg['entries']
    assert s['topicLabs'] == 65 and s['tools'] == 31
    assert s['moduleSimulations'] == 6  # Google Ads + 5 P1 sims
    assert s['teamPorts'] == 5
    assert s['total'] == 65 + 31 + 6 + 5 + 2  # + AI tutor/videos draft
    kinds = {e['kind'] for e in entries}
    assert {'module-simulation', 'topic-lab', 'tool', 'team-port'} <= kinds
    # Every entry is clickable to its own practice page + explore metadata.
    assert all(e['href'].startswith('/') for e in entries)
    assert all(e['difficulty'] in ('Beginner', 'Intermediate', 'Advanced')
               for e in entries)
    assert all(e['phase'] in (1, 2, 3, 4, None) for e in entries)


def test_team_ports_have_dedicated_practice_routes():
    entries = {e['key']: e for e in build_simulation_registry()['entries']}
    for key in ('budget-calculator', 'optimisation-challenge',
                'search-terms', 'm01-strategy-lab',
                'message-match-checker'):
        e = entries[key]
        assert e['kind'] == 'team-port' and e['status'] == 'playable'
        assert e['href'] == f'/simulators/practice/{key}'
    # Labs/tools/sims keep their existing dedicated routes.
    assert entries['google-ads']['href'] == '/simulate/google-ads'
    lab = next(e for e in entries.values() if e['kind'] == 'topic-lab')
    assert lab['href'].startswith('/labs/')
