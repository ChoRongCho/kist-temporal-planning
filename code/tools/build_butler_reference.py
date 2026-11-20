#!/usr/bin/env python3
"""Construct and replay a serial FO feasibility witness, NOT an OPTIC solution.

Usage: python3 code/tools/build_butler_reference.py p5 OUTPUT_DIRECTORY
The current butler_fo workload is fixed: two meals, one pot, one grocery list,
one laundry batch. Garments, dirty rooms and navigation are read from the problem.
"""
from pathlib import Path
import collections
import heapq
import json
import sys
from validate_fo_plan import parse, section, replay

ROOT = Path(__file__).resolve().parents[2]


def build(instance, output):
    folder = ROOT / 'code/data/benchmarks/02_butler_fo'
    domain, problem = folder / 'domain.pddl', folder / 'instance' / (instance + '.pddl')
    d, p = parse(domain), parse(problem)
    actions = {a[1]: dict(zip(a[2::2], a[3::2])) for a in d if isinstance(a, list) and a[0] == ':durative-action'}
    initial = section(p, ':init')[1:]
    facts = {tuple(f) for f in initial if all(isinstance(v, str) for v in f)}
    numbers = {tuple(f[1]): float(f[2]) for f in initial if f[0] == '='}
    garments = sorted(f[1] for f in initial if f[0] == 'garment')
    dirty_rooms = sorted(f[1] for f in initial if f[0] == 'untidy' and f[1] != 'kitchen')
    graph = collections.defaultdict(list)
    for f in initial:
        if f[0] == 'connected':
            graph[f[1]].append((f[2], numbers[('travel-time', f[1], f[2])]))
    now, location, rows = 0.0, 'kitchen', []

    def add(name, args, start=None):
        a = actions[name]
        values = args.split()
        assert len(values) == len(a[':parameters'])
        binding = dict(zip(a[':parameters'], values))
        duration = a[':duration'][2]
        if isinstance(duration, list):
            duration = numbers[tuple(binding.get(v, v) for v in duration)]
        duration = float(duration)
        begin = round(now if start is None else start, 3)
        row = dict(name=name, args=args, start=begin, end=round(begin + duration, 3), duration=duration)
        rows.append(row)
        return row

    def op(name, args):
        nonlocal now
        row = add(name, args)
        now = round(row['end'] + .001, 3)

    def process(env, args, setup, setup_args, automatic, auto_args):
        nonlocal now
        envelope = add(env, args)
        operation = add(setup, setup_args, envelope['start'] + .001)
        cycle = add(automatic, auto_args, operation['end'] + .001)
        assert cycle['end'] < envelope['end']
        now = round(envelope['end'] + .001, 3)

    def travel(destination):
        nonlocal location
        queue = [(0, location, [])]
        visited = set()
        while queue:
            cost, node, path = heapq.heappop(queue)
            if node in visited:
                continue
            visited.add(node)
            if node == destination:
                for source, target in path:
                    op('navigate', source + ' ' + target)
                location = destination
                return
            for neighbor, duration in graph[node]:
                heapq.heappush(queue, (cost + duration, neighbor, path + [(node, neighbor)]))
        raise ValueError('No route to ' + destination)

    def cook(meal):
        op('prepare_ingredients', meal + ' kitchen')
        process('cooking_process', meal + ' pot1 kitchen', 'start_cooking', meal + ' kitchen', 'cooking_cycle', meal + ' kitchen')
        op('turn_off_stove', meal + ' kitchen')
        op('plate_meal', meal + ' pot1 tray_' + meal + ' kitchen')

    def wash_pot():
        op('load_dishwasher', 'pot1 kitchen')
        process('dishwasher_process', 'pot1 kitchen', 'start_dishwasher', 'pot1 kitchen', 'dishwashing_cycle', 'pot1')
        op('unload_dishwasher', 'pot1 kitchen')
        op('store_clean_dishes', 'pot1 kitchen')

    def clean_room(room):
        travel(room)
        if ('untidy', room) in facts:
            op('tidy_room', room)
        travel('kitchen')
        op('pick_up', 'vacuum1 kitchen')
        travel(room); op('vacuum_room', room + ' vacuum1'); travel('kitchen')
        op('put_down', 'vacuum1 kitchen'); op('pick_up', 'mop1 kitchen')
        travel(room)
        process('floor_cleaning_process', room + ' mop1', 'mop_floor', room + ' mop1', 'floor_drying', room)
        travel('kitchen'); op('put_down', 'mop1 kitchen')

    cook('breakfast'); wash_pot()
    travel('bedroom')
    for g in garments:
        op('collect_laundry', g + ' laundry1 laundry_basket1 bedroom')
    op('pick_up', 'laundry_basket1 bedroom'); travel('laundry_room'); op('put_down', 'laundry_basket1 laundry_room')
    op('load_washer', 'laundry1 laundry_basket1 laundry_room')
    process('washer_process', 'laundry1 laundry_room', 'start_washer', 'laundry1 laundry_room', 'washing_cycle', 'laundry1')
    op('transfer_to_dryer', 'laundry1 laundry_room')
    process('dryer_process', 'laundry1 laundry_room', 'start_dryer', 'laundry1 laundry_room', 'drying_cycle', 'laundry1')
    op('unload_dryer', 'laundry1 laundry_basket1 laundry_room')
    for g in garments:
        op('fold_laundry', g + ' laundry1 laundry_basket1 laundry_room')
    op('pick_up', 'laundry_basket1 laundry_room'); travel('bedroom'); op('put_down', 'laundry_basket1 bedroom')
    for g in garments:
        op('store_laundry', g + ' laundry1 laundry_basket1 wardrobe1 bedroom')
    travel('kitchen'); op('pick_up', 'shopping_bag1 kitchen'); travel('shop'); op('put_down', 'shopping_bag1 shop')
    now = max(now, 3600.001)
    op('collect_groceries', 'groceries1 shopping_bag1 shop'); op('pay_for_groceries', 'groceries1 shop')
    op('pick_up', 'shopping_bag1 shop'); travel('kitchen'); op('put_down', 'shopping_bag1 kitchen')
    op('store_groceries', 'groceries1 shopping_bag1 kitchen')
    for room in dirty_rooms:
        clean_room(room)
    now = max(now, 28800.001)
    cook('dinner'); wash_pot(); clean_room('kitchen')
    output = Path(output); output.mkdir(parents=True, exist_ok=True)
    plan = output / (instance + '.reference.plan')
    plan.write_text('; Constructed FO reference, not OPTIC search output.\n' + '\n'.join(
        f"{r['start']:.3f}: ({r['name']} {r['args']}) [{r['duration']:.3f}]" for r in sorted(rows, key=lambda r: r['start'])) + '\n')
    result = replay(domain, problem, plan)
    result['plan_source'] = 'constructed serial feasibility witness, not OPTIC'
    (output / (instance + '.reference.json')).write_text(json.dumps(result, indent=2) + '\n')
    return plan, result


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    plan, result = build(sys.argv[1], sys.argv[2])
    print(json.dumps({'plan': str(plan), 'status': result['status'], 'makespan_seconds': result['makespan_seconds'], 'goal_count': result['goal_count']}, indent=2))
