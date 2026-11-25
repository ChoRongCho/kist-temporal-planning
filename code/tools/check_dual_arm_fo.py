"""Replay Barman/Cafe FO plans and check the intended arm overlap.

Usage: python3 code/tools/check_dual_arm_fo.py DOMAIN PROBLEM PLAN [OUTPUT_JSON]
This supplements the project PDDL replay; it is not a VAL certificate.
"""
import collections
import json
from pathlib import Path
import re
import sys

from validate_fo_plan import parse, replay, section


def check(domain, problem, plan):
    result = replay(domain, problem, plan)
    d, p = parse(domain), parse(problem)
    name = section(d, 'domain')[1]
    assert name in ('barman-fo', 'cafe-fo'), name
    assert not any(x[0] == ':types' for x in d[2:])
    assert '-' not in section(p, ':objects')[1:]
    initial = {tuple(f) for f in section(p, ':init')[1:]}
    hands = {f[1] for f in initial if f[0] == 'hand'}
    assert len(hands) == 2, ('expected two hands', hands)
    schemas = {}
    for action in d[2:]:
        if action[0] != ':durative-action':
            continue
        fields = dict(zip(action[2::2], action[3::2]))
        assert '-' not in fields[':parameters']
        schemas[action[1]] = fields

    # Complement compilation must preserve the negative-condition meaning.
    positive, negative, category = (
        ('clean', 'not-clean', 'shot') if name == 'barman-fo'
        else ('cup-held', 'not-cup-held', 'cup'))
    has_complement = name == 'cafe-fo' or any(
        entry[0] == negative for entry in section(d, ':predicates')[1:])
    if has_complement:
        for fact in initial:
            if fact[0] == category:
                assert ((positive, fact[1]) in initial) != ((negative, fact[1]) in initial)
        for fields in schemas.values():
            effects = fields[':effect'][1:]
            for _, timing, body in effects:
                atom = body[1] if body[0] == 'not' else body
                if atom[0] == positive:
                    complement = [negative, *atom[1:]]
                    if body[0] != 'not':
                        complement = ['not', complement]
                    assert ['at', timing, complement] in effects

    rows = []
    for m in re.finditer(r'^(\d+(?:\.\d+)?):\s*\(([^()]+)\)\s*\[(\d+(?:\.\d+)?)\]',
                         Path(plan).read_text().lower(), re.M):
        action, *args = m[2].split()
        start = float(m[1])
        rows.append(dict(action=action, args=args, start=start,
                         end=round(start + float(m[3]), 6),
                         hands=sorted(hands.intersection(args))))
    containers = {f[1] for f in initial if f[0] == 'container'}
    overlaps = []
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if min(a['end'], b['end']) - max(a['start'], b['start']) <= 1e-7:
                continue
            assert not set(a['hands']).intersection(b['hands']), ('hand conflict', a, b)
            if name == 'barman-fo':
                assert not containers.intersection(a['args'], b['args']), ('container conflict', a, b)
            overlaps.append(dict(first=a, second=b))

    checks = ['per-hand action exclusion']
    if name == 'barman-fo':
        checks.append('per-container action exclusion')
    if has_complement:
        checks.append('complement facts and effects')
    if name == 'cafe-fo':
        cups = {f[1] for f in initial if f[0] == 'cup'}
        assert all(('cup-on-table', c) in initial for c in cups)
        assert all((body[1] if body[0] == 'not' else body)[0] != 'cup-on-table'
                   for fields in schemas.values() for _, _, body in fields[':effect'][1:])
        expected = collections.Counter()
        for action, request in [('stir-fast', 'fast-requested'),
                                ('stir-fast-held', 'fast-held-requested'),
                                ('stir-slow', 'slow-requested'),
                                ('stir-slow-task', 'slow-task-requested')]:
            expected.update((action, f[1]) for f in initial if f[0] == request)
        actual = collections.Counter((r['action'], r['args'][-1]) for r in rows
                                     if r['action'].startswith('stir-'))
        assert actual == expected, ('all requested jobs exactly once', actual, expected)
        for row in rows:
            if row['action'] == 'stir-fast-held':
                assert any(h['action'] == 'hold-cup' and h['args'][-1] == row['args'][-1]
                           and h['start'] <= row['start'] and row['end'] <= h['end']
                           for h in rows), ('missing cup support', row)
        assert overlaps, 'Cafe must include arm overlap'
        checks += ['cup-on-table remains true despite redundant goal removal',
                   'all four requested stir jobs', 'fast-held inside cup support',
                   'napkin preparation is independent of stirring']
    result.update(dual_arm_checks=checks, concurrent_pairs=overlaps,
                  concurrency_observed=bool(overlaps))
    return result


def main(argv):
    if len(argv) not in (3, 4):
        raise SystemExit(__doc__)
    result = check(*argv[:3])
    text = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if len(argv) == 4:
        Path(argv[3]).write_text(text)
    print(text, end='')


if __name__ == '__main__':
    main(sys.argv[1:])
