"""Supply the real TP-MCTS leaf to the selected temporal reference components."""
from collections import defaultdict
from contextlib import ExitStack
from dataclasses import dataclass
from fractions import Fraction
import os
from pathlib import Path
import time

from .leaf_pddl import physical_graph_leaf, project
from .bundle_leaf_pddl import BundleLeafPddl
from .leaf_task import GroundTask, literals
from .landmark_prefix import fixed_landmark_prefix
from .pddl_adapter import PDDL_ENDPOINT_SEPARATION, UnsupportedModel
from .pddl_replay import PddlReplay
from .sapa_leaf import sapa_input
from .yaml_leaf_pddl import YamlLeafPddl


COMPONENTS = {
    'variant:sapa_goal_time_sum': ('variant:sapa_goal_time_sum',),
    'variant:optic_length_control': ('optic',),
    'variant:optic_length_x_sapa_slack': ('optic','sapa_min_slack'),
    'variant:optic_length_x_lpg_threats': ('optic','lpg_time_threats'),
    'variant:optic_length_x_til_relaxed': ('optic','til_relaxed'),
}
EXTERNAL = {'optic','til_relaxed'}
SAPA = {'sapa_maxspan', 'sapa_sumduration', 'sapa_min_slack', 'variant:sapa_goal_time_sum'}


def literal_ids(facts, order):
    out = []
    for literal in facts:
        i = literal if literal >= 0 else ~literal
        out.append(2 * order.get(i, i) + (literal < 0))
    return sorted(out)


@dataclass
class GraphEvent:
    mate: int
    stage: int
    lo: Fraction
    hi: Fraction
    fixed: Fraction
    earliest: Fraction
    pre: frozenset
    effects: frozenset
    invariant: frozenset


def graph_input(task, ops, calendar, now, request, history=None, observed_ends=None, order=None):
    # Landmarks can be satisfied by events that already occurred. LPG schedules
    # candidate insertions in the remaining plan, with its origin at the leaf.
    origin = now if history is None else 0
    leaf_time = now - origin
    order = order or {}
    current = task.signed_state(request['state'])
    initial = current
    fact_count = task.n
    goals = set(task.goals)
    checkpoints = []
    pending = defaultdict(list)
    for i, t in request['pending']:
        pending[i].append(Fraction(t) - origin)
    events = []
    always_true = {~literal for literal in task.impossible}
    def add(mate, stage, lo, hi, fixed, event, inv=(), earliest=0):
        first = len(events)
        if stage == 1 and mate < 0:
            mate = first + 1
        events.append(GraphEvent(mate, stage, lo, hi, fixed, earliest,
                                 event.pre - always_true, event.effects, set(inv) - always_true))
        return first

    unpaired = pending
    if history is not None:
        initial, fact_count, unpaired = fixed_landmark_prefix(task, history, pending, ops, add, observed_ends, order)
    fixed_ends = defaultdict(set)
    for op in ops:
        if op.end_id < 0:
            add(-1, 0, 0, 0, -1, op.start, earliest=leaf_time)
        else:
            first = add(-1, 1, op.lo, op.hi, -1, op.start, op.invariant, leaf_time)
            add(first, 2, op.lo, op.hi, -1, op.end, op.invariant, leaf_time)
            if op.end_id in unpaired:
                fixed_ends[op.end_id].add((op.end, op.invariant))
    for i, op in (observed_ends or {}).items():
        fixed_ends[i] = {(op.end, op.invariant)}
    for i, at_times in unpaired.items():
        for end, inv in sorted(fixed_ends[i], key=lambda pair: (
                sorted(pair[0].pre), sorted(pair[0].effects), sorted(pair[1]))):
            for at in at_times:
                add(-1, 2, 0, 0, at, end, inv)
    timeline = defaultdict(list)
    mutable = {f if f>=0 else ~f for op in ops for e in (op.start,op.end) for f in e.effects}
    for t,end_id,event in calendar:
        for f in event.effects:
            base=f if f>=0 else ~f
            if base not in mutable:
                timeline[base].append((t-origin,f>=0,end_id in pending))
        if end_id in pending:
            added=set(event.pre)
            for f in added:
                checkpoints.append((f, t-origin))
            goals.update(added)
            add(-1,0,0,0,t-origin,event)
    windows={}
    for f, changes in timeline.items():
        for literal in (f,~f):
            intervals=[]
            start=leaf_time if literal in current else None
            for at,sign,future in sorted(changes):
                if not future: continue
                positive=(literal==f)==sign
                if positive and start is None: start=at
                if not positive and start is not None:
                    intervals.append((start,at)); start=None
            if start is not None: intervals.append((start,-1))
            windows[literal]=intervals
    # The deterministic graph encodes strict causal precedence numerically.
    # Its convention belongs to the heuristic, independently of whether the
    # execution STN permits dispatching two endpoints at the same time.
    precedence_gap = max(task.gap, PDDL_ENDPOINT_SEPARATION)
    fields=[str(2*fact_count),str(float(precedence_gap)),str(float(leaf_time))]
    def values(lits):
        encoded=literal_ids(lits, order)
        fields.extend(map(str,[len(encoded),*encoded]))
    values(initial);values(goals);values(task.goals)
    finish = max([leaf_time] + [at for i in task.required_ends for at in pending.get(i, ())])
    fields.extend((str(float(task.deadline-origin) if task.deadline is not None else -1), str(float(finish)),
                   str(len(checkpoints))))
    for f, at in sorted(checkpoints):
        fields.extend([str(literal_ids([f], order)[0]),str(float(at))])
    fields.append(str(len(events)))
    for event in events:
        fields.extend(map(str,(event.mate,event.stage,float(event.lo),float(event.hi),
                               float(event.fixed),float(event.earliest))))
        for terms in (event.pre, event.effects, event.invariant): values(terms)
    fields.append(str(len(windows)))
    for f,intervals in windows.items():
        fields.extend([str(literal_ids([f], order)[0]),str(len(intervals))])
        for lo,hi in intervals: fields.extend([str(float(lo)),str(float(hi))])
    return ' '.join(fields)


class PaperLeaf:
    def __init__(self,native,name,model,source=None,original=None,options=None):
        self.native=native
        self.name=name
        self.task=GroundTask(model,source)
        self.parts=COMPONENTS.get(name,(name,))
        self.original = original or getattr(source, 'pddl_paths', None)
        self.yaml_pddl = YamlLeafPddl(source) if hasattr(source, 'metadata') else None
        self.bundle_pddl = (BundleLeafPddl(self.task, source) if hasattr(source, 'snap_labels') and
                            EXTERNAL.intersection(self.parts) else None)
        self.resources=ExitStack()
        self.references={}
        self.last={}
        base=Path(__file__).resolve().parents[1]/'build'
        try:
            folded = {hold for _,hold in self.task.start_outcome_holds.values()}
            if not self.original and EXTERNAL.intersection(self.parts) and any(
                    a[5] and i not in folded for i,a in enumerate(self.task.actions)):
                # A PDDL TIL can encode an absolute date, but it cannot force a
                # new action to start at the exact instant a future outcome occurs.
                raise UnsupportedModel(
                    'Reference PDDL projection cannot represent a trigger-relative mandatory '
                    'automatic start at the same timestamp; it would allow delaying the timer.')
            for part in self.parts:
                if part not in EXTERNAL: continue
                if part=='optic':
                    binary=(getattr(options,'optic_binary',None) or os.environ.get('OPTIC_REPLAY_BINARY')
                            or base/'optic-reference/optic-clp')
                    colin=None
                else:
                    binary=(getattr(options,'trh_binary',None) or os.environ.get('TIL_RELAXED_BINARY')
                            or base/'til-reference/colin-trh')
                    colin=(getattr(options,'colin_binary',None) or os.environ.get('COLIN_SUBPLANNER_BINARY')
                           or base/'til-reference/colin-clp')
                paths = self.original or ('.','.')
                engine=PddlReplay(binary,*paths,source if self.original else None,subplanner=colin)
                self.references[part]=self.resources.enter_context(engine)
            if 'sapa_min_slack' in self.parts and self.task.deadline is None:
                # A TIL changing a fact is not a deadline on a goal.
                def requires_goal(i):
                    end = self.task.actions[i][1]
                    a = self.task.actions[end]
                    guards = self.task.stage_pre.get(end, literals(a[6], a[7]))
                    return guards - self.task.ignore - {a[2]}
                if not any(requires_goal(i) for i in self.task.timed):
                    raise UnsupportedModel('Sapa Minimum Slack requires a finite goal deadline')
        except BaseException:
            self.resources.close()
            raise

    def close(self):
        self.resources.close()

    def evaluate(self,request,deadline,limits):
        task=self.task
        scenario=task.sample(request['scenario_seed'])
        ops=task.operators(scenario)
        calendar=task.calendar(scenario)
        history=task.prefix(request)
        now=Fraction(request['now'])
        pddl=None
        physical = None
        use_original = (self.references and self.original and
                        task.matches_pddl_effects(scenario, history))
        pddl_input = None
        components={}
        for part in self.parts:
            if part in EXTERNAL:
                engine=self.references[part]
                if use_original:
                    pddl_input = 'original_pddl'
                    prefix=[(a,t) for a,t,_ in history]
                    raw=engine.evaluate(prefix,deadline,limits)
                else:
                    if pddl is None:
                        pddl = self.yaml_pddl.project(scenario, request) if self.yaml_pddl else None
                        pddl_input = 'physical_schemas'
                        if self.bundle_pddl:
                            pddl = self.bundle_pddl.project(scenario, request, history)
                            pddl_input = 'offline_bundle_schemas'
                        if pddl is None:
                            pddl = project(task,ops,calendar,history)
                            pddl_input = 'grounded_scenario'
                    raw = engine.evaluate_projection(pddl, deadline, limits)
            else:
                if physical is None:
                    physical = physical_graph_leaf(task, ops, history, request)
                future, past, leaf, observed = physical
                order = None
                if self.yaml_pddl and part in ('temporal_landmark', 'lpg_time_threats', 'sapa_sumduration'):
                    order = self.yaml_pddl.graph_order(scenario)
                    if order:
                        def action_order(op):
                            j = self.yaml_pddl.source.metadata[op.start_id]['source']
                            label = self.yaml_pddl.data['grounded'][j]['name']
                            return order[1].get(label, len(order[1]))
                        future = sorted(future, key=action_order)
                if part in SAPA:
                    graph,has_deadline=sapa_input(task,future,calendar,now,leaf,observed)
                    if part=='sapa_min_slack' and not has_deadline:
                        raise UnsupportedModel('Sapa Minimum Slack requires a remaining goal deadline')
                else:
                    graph=graph_input(task,future,calendar,now,leaf,
                                      past if part=='temporal_landmark' else None, observed,
                                      order[0] if order else None)
                result=self.native.request(f'LEAF_COST {part} {graph}\n',deadline)['leaf_cost']
                raw=None if result=='dead_end' else float(result)
            components[part]=raw
        self.last={'components':components,'scenario_seed':request['scenario_seed']}
        if pddl_input:
            self.last['reference_input'] = pddl_input
        if any(h is None for h in components.values()): return None
        if len(self.parts)==1: return components[self.parts[0]]
        a,b=components.values()
        return a+b+a*b  # 1/(1+h) = 1/(1+a) * 1/(1+b)


def install(native,name,source=None,original=None,options=None):
    data=native.request('LEAF_MODEL\n',time.monotonic()+10)
    native.paper_leaf=PaperLeaf(native,name,data,source,original,options)
    return native.request(f'PAPER_LEAF {name}\n',time.monotonic()+5)
