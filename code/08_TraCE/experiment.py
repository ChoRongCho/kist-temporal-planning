#!/usr/bin/env python3
"""Reproducible small-scale checks of the independent TraCE prototype."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def fixture(folder, rooms=1, deadline=100, cooking=30):
    folder.mkdir(parents=True, exist_ok=True)
    domain = '''(define (domain serving-po)
 (:requirements :strips :typing :durative-actions :negative-preconditions :timed-initial-literals)
 (:types room)
 (:predicates (idle) (window) (not-started) (ready) (cooking) (cooked) (served)
              (dirty ?r - room) (done ?r - room))
 (:durative-action setup :parameters () :duration (= ?duration 1)
  :condition (and (at start (idle)) (at start (not-started)))
  :effect (and (at start (not (idle))) (at start (not (not-started)))
               (at end (idle)) (at end (ready))))
 (:durative-action cook :parameters () :duration (= ?duration COOKTIME)
  :condition (and (at start (ready)) (over all (window)))
  :effect (and (at start (not (ready))) (at start (cooking))
               (at end (not (cooking))) (at end (cooked))))
 (:durative-action inspect :parameters (?r - room) :duration (= ?duration 2)
  :condition (and (at start (idle)) (at start (cooking)))
  :effect (and (at start (not (idle))) (at end (idle)))
  :observe (and (at end (dirty ?r))))
 (:durative-action clean :parameters (?r - room) :duration (= ?duration 4)
  :condition (and (at start (idle)) (at start (dirty ?r)) (at start (not (done ?r))))
  :effect (and (at start (not (idle))) (at end (idle)) (at end (done ?r))))
 (:durative-action serve :parameters () :duration (= ?duration 2)
  :condition (and (at start (idle)) (at start (cooked)) (at start (not (served)))
                  (over all (window)))
  :effect (and (at start (not (idle))) (at end (idle)) (at end (served))))
)'''.replace('COOKTIME', str(cooking))
    names = ['r'+str(i) for i in range(rooms)]
    problem = '''(define (problem serving) (:domain serving-po)
 (:objects NAMES - room)
 (:init (idle) (window) (not-started) (at DEADLINE (not (window))))
 (:goal (and (served) GOALS)) (:metric minimize (total-time)))'''.replace(
        'NAMES', ' '.join(names)).replace('DEADLINE', str(deadline)).replace(
        'GOALS', ' '.join('(done '+n+')' for n in names))
    knowledge = '''(define (knowledge serving-po) (:problem serving)
 (:unknown-literals UNKNOWNS) (:knowledge-updates OUTCOMES))'''.replace(
        'UNKNOWNS', ' '.join('(dirty '+n+')' for n in names)).replace(
        'OUTCOMES', ' '.join('(oneof (dirty '+n+') (and (not (dirty '+n+')) (done '+n+')))' for n in names))
    paths = [folder / x for x in ('domain.pddl', 'problem.pddl', 'knowledge.pddl')]
    for path, text in zip(paths, (domain, problem, knowledge)):
        path.write_text(text+'\n')
    return paths


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    parser.add_argument('--optic', default='planners/optic-cplex')
    parser.add_argument('--sizes', type=int, nargs='+', default=[1, 2, 4])
    parser.add_argument('--seconds', type=float, default=30)
    parser.add_argument('--upstream', action='store_true')
    args = parser.parse_args()
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    cases = []
    for n in args.sizes:
        cases.append(('serving_'+str(n), fixture(output/'inputs'/('serving_'+str(n)), n), True))
    cases.append(('impossible_deadline', fixture(output/'inputs'/'impossible_deadline', 1, deadline=5), False))
    if args.upstream:
        upstream = HERE/'benchmarks'/'valve manipulation'
        from trace import parse, section, sexp
        p = parse((upstream/'vm_00.pddl').read_text())
        k = parse((upstream/'vm_knowledge.pddl').read_text())
        known = {tuple(x) for x in section(p, ':init')[1:] if x[0]=='state_on'}
        unknown = section(k, ':unknown-literals')
        unknown[:] = [unknown[0], *(x for x in unknown[1:] if tuple(x) not in known)]
        updates = section(k, ':knowledge-updates')
        updates[:] = [updates[0], *(x for x in updates[1:] if tuple(x[1]) not in known)]
        section(k, ':problem')[1] = 'vm_00'
        knowledge = output/'inputs'/'vm_00_knowledge.pddl'
        knowledge.write_text(sexp(k)+'\n')
        (output/'inputs'/'vm_00_adaptation.json').write_text(json.dumps({
            'source': str(upstream/'vm_knowledge.pddl'),
            'reason': 'Shared knowledge file names vm_06 and lists state_on v3..v20 that vm_00 explicitly knows',
            'change': 'Keep only groups for initially unknown v1/v2; retain original domain/problem (name normalized at compile)',
            'remaining_unknown_literals': unknown[1:]}, indent=2)+'\n')
        cases.append(('upstream_vm_00', [upstream/'vm.pddl', upstream/'vm_00.pddl', knowledge], None))
    summary = []
    for name, paths, expected in cases:
        command = [sys.executable, str(HERE/'trace.py'), '--domain', str(paths[0]),
                   '--problem', str(paths[1]), '--knowledge', str(paths[2]),
                   '--optic', args.optic, '--seconds', str(args.seconds),
                   '--output', str(output/name)]
        proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        (output/(name+'.log')).write_text(proc.stdout)
        data = json.loads((output/name/'summary.json').read_text())
        row = {'case': name, 'status': data['status'], 'wall_seconds': data['wall_seconds'],
               'optic_calls': len(data['calls']), 'policy_nodes': data['policy_nodes'],
               'validation': data.get('validation'), 'reason': data.get('reason')}
        if expected is not None:
            row['expected_result_observed'] = (data['status'] == 'solved') if expected else data['status'] == 'no_plan_found'
        summary.append(row)
        (output/'suite.json').write_text(json.dumps(summary, indent=2)+'\n')
        print(json.dumps(row), flush=True)
    return 1 if any(r.get('expected_result_observed') is False for r in summary) else 0


if __name__ == '__main__':
    raise SystemExit(main())
