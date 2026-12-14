"""Replay a physical FO witness through the compiled C++ model, without search."""
import re
from fractions import Fraction
from pathlib import Path
import networkx as nx
from python.model_input.native_format import export_model
from compare_tp_mcts_fo import NativeSession
from validate_fo_plan import replay


def exact_session(finite):
    # Integer compiler units avoid rounding forced decimal dispatch times.
    # The resulting STN has exactly the ordinary FO adapter's 1ms gap.
    gap = Fraction(finite.scale, 1000)
    payload = export_model(finite.converted, time_scale=1, epsilon=gap,
        initial_starts=[f'start_{v.name}' for v in finite.variants if v.calendar])
    return NativeSession(payload, 0)


def snap_id(finite, schema, arguments, stage='start'):
    gid = next(i for i, a in enumerate(finite.physical.actions)
               if a.schema == schema and a.arguments == tuple(arguments))
    return [i for i, a in enumerate(finite.actions) if a.name.startswith(stage+'_')
            and finite.by_name[a.name.split('_', 1)[1]].original == gid]


def replay_witness(finite, domain, problem, source_plan, output_plan):
    original = replay(domain, problem, source_plan)
    assert original['status'] == 'replayed'
    rows, events = [], []
    for line in Path(source_plan).read_text().splitlines():
        match = re.match(r'([\d.]+):\s*\(([^)]+)\)\s*\[([\d.]+)\]', line)
        if not match:
            continue
        time, action, duration = match.groups()
        name, *args = action.split()
        start, duration = Fraction(time)*finite.scale, Fraction(duration)*finite.scale
        assert start.denominator == duration.denominator == 1
        row = dict(name=name, args=args, duration=int(duration))
        rid = len(rows); rows.append(row)
        events.extend([(int(start), 1, rid, 'start'),
                       (int(start+duration), 0, rid, 'end')])
    finish = max(e[0] for e in events)
    events.extend((v.duration, -1, v.name, 'calendar') for v in finite.variants
                  if v.calendar and v.duration <= finish)
    events.sort(key=lambda e: (e[0], e[1], str(e[2])))
    # Preserve event order, all fixed durations and public calendar times.
    # Shift the witness only as needed for the adapter's existing endpoint gap.
    graph = nx.DiGraph(); origin, source = 'origin', 'source'
    graph.add_node(origin)
    def edge(u, v, weight):
        if not graph.has_edge(u, v) or graph[u][v]['weight'] > weight:
            graph.add_edge(u, v, weight=weight)
    previous = origin
    for time, _, ident, stage in events:
        node = (stage, ident)
        edge(node, previous, -Fraction(finite.scale, 1000)); previous = node
        if stage == 'calendar':
            edge(origin, node, time); edge(node, origin, -time)
    for i, row in enumerate(rows):
        edge(('start', i), ('end', i), row['duration'])
        edge(('end', i), ('start', i), -row['duration'])
    for node in list(graph): edge(source, node, 0)
    distances = nx.single_source_bellman_ford_path_length(graph, source)
    times = {n: t-distances[origin] for n, t in distances.items() if n != source}
    Path(output_plan).write_text('\n'.join(
        f"{float(times[('start', i)]/finite.scale):.6f}: ({r['name']} {' '.join(r['args'])}) "
        f"[{r['duration']/finite.scale:.6f}]" for i, r in enumerate(rows))+'\n')
    validation = replay(domain, problem, output_plan)
    opened, count = {}, 0
    session = exact_session(finite)
    try:
        for _, _, ident, stage in events:
            state = session.snapshot()
            if stage == 'calendar':
                aid = next(i for i, a in enumerate(finite.actions) if a.name == 'end_'+ident)
            elif stage == 'end':
                variant = opened.pop(ident)
                aid = next(i for i, a in enumerate(finite.actions) if a.name == 'end_'+variant)
            else:
                row = rows[ident]
                candidates = set(snap_id(finite, row['name'], row['args'])) & set(state['mdp_legal'])
                # End-only numeric writes can have several start variants. The
                # fixed witness supplies the endpoint binding; this does not
                # add a selection rule or restriction to the running planner.
                facts = {finite.fact_order[i] for i in state['state']}
                def matching_quantity_binding(i):
                    snap = finite.actions[i]
                    after_start = (facts | snap.add_effects) - snap.del_effects
                    variant = finite.by_name[snap.name.split('_', 1)[1]]
                    return all((finite.fluents[f]() in after_start) == value
                               for f, value in variant.conditions['end'] if f[0] == '@quantity')
                candidates = {i for i in candidates if matching_quantity_binding(i)}
                assert len(candidates) == 1, (stage, row, candidates)
                aid = candidates.pop(); opened[ident] = finite.actions[aid].name.split('_', 1)[1]
            assert aid in state['mdp_legal'], (stage, ident, finite.actions[aid].name)
            at = times[(stage, ident)]
            assert Fraction(at).denominator == 1
            session.native.request(f'APPLY {aid} 1 {int(at)}\n', session.deadline)
            count += 1
        final = session.snapshot()
        assert final['terminal'], final
    finally:
        session.close()
    return dict(physical_actions=len(rows), compiled_snaps=count,
                compiled_goal=True, physical_replay=validation,
                note='Feasibility witness with the existing 1ms endpoint gap; no MCTS search or benchmark modification.')
