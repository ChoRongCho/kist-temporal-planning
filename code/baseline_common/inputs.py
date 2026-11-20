"""Read the same source bytes, and reject unsupported semantics explicitly."""
import hashlib
from pathlib import Path
import sys

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE / 'reference/00_changmin'))
from baseline_runtime.input import load_bundle, load_scenario
from baseline_runtime.model import holds
from baseline_runtime.paths import DEFAULT_INSTANCE, bundle_paths

NAMES = {'tp_mcts': 'TP-MCTS', 'hops': 'HOPS-temporal-adaptation',
         'onplan': 'OnPlan-temporal-adaptation', 'rae_upom': 'RAE-UPOM-temporal-adaptation',
         'mrta': 'MRTA-Python-common-input', 'pdts_ipdts': 'PDTS-state-graph-adaptation',
         'modular_printers': 'Modular-Printers-unimplemented'}


def add_inputs(parser):
    parser.add_argument('--scenario', type=Path, help='temporal-baseline-1 JSON')
    parser.add_argument('--instance', help='Directory inside code/data; default ' + DEFAULT_INSTANCE)
    parser.add_argument('--domain', type=Path)
    parser.add_argument('--problem', type=Path)
    parser.add_argument('--config', type=Path)
    parser.add_argument('--check-input', action='store_true', help='Validate and report support without solving')


def load(args):
    if args.scenario:
        if any((args.instance, args.domain, args.problem, args.config)):
            raise ValueError('Use --scenario OR --instance OR --domain/--problem/--config')
        files = {'scenario': args.scenario.expanduser().resolve()}
        parsed = load_scenario(files['scenario'])
    else:
        paths = bundle_paths(args.domain, args.problem, args.config, args.instance)
        files = dict(zip(('domain', 'problem', 'config'), paths))
        from baseline_runtime.input import read_json
        header = read_json(paths[2])
        if isinstance(header,dict) and header.get('format') == 'temporal-sensing-1':
            from .sensing import load_bundle as load_sensing_bundle
            parsed = load_sensing_bundle(*paths)
        else:
            parsed = load_bundle(*paths)
    hashes = {k: hashlib.sha256(p.read_bytes()).hexdigest() for k, p in files.items()}
    return parsed, files, hashes


def stochastic(model):
    return any(sum(o.probability > 0 for o in c.outcomes) > 1
               for a in model.actions.values() for g in a.start_groups + a.end_groups for c in g.cases)


def independent_jobs(model, events):
    """Exact, deliberately narrow MRTA projection: mandatory independent end-effect jobs.

    Static preconditions are checked. No precedence, alternatives, deletion,
    release times, stochastic effects or interrupt semantics are discarded.
    """
    reasons = []
    actions = list(model.actions.values())
    if events or model.finish_at_deadline:
        reasons.append('MRTA adapter does not encode exogenous events or whole-shift monitoring')
    if model.initial.failure or model.safety:
        reasons.append('MRTA adapter requires a valid initial state and no safety predicates')
    if not actions:
        reasons.append('MRTA adapter requires at least one mandatory job')
    goals = {lit for g in model.initial.goals for lit in g.conditions}
    if not goals or any(not v or n in model.initial.facts for n, v in goals):
        reasons.append('MRTA adapter requires positive initially-unsatisfied goals')
    producers = {}
    writes = {n for a in actions for n, _ in a.start_effects + a.end_effects}
    for a in actions:
        if a.name == 't_R':
            reasons.append('t_R is reserved for the native recharge task')
        if a.start_groups or a.end_groups:
            reasons.append(a.name + ': probabilistic/conditional effect groups are unsupported by MRTA adapter')
        if a.duration <= 0 or a.start_effects or a.cleanup or a.earliest:
            reasons.append(a.name + ': requires positive duration, end-only effects, no interrupt/release')
        if a.latest_end <= 0:
            reasons.append(a.name + ': native job deadline must be positive')
        conditions = a.start + a.overall + a.end
        if not holds(model.initial.facts, conditions) or any(n in writes for n, _ in conditions):
            reasons.append(a.name + ': dynamic or initially-unsatisfied conditions require symbolic planning')
        effects = set(a.end_effects)
        if not effects or any(not v for _, v in effects) or not effects.intersection(goals):
            reasons.append(a.name + ': requires positive end effects and a mandatory goal contribution')
        for lit in effects:
            producers.setdefault(lit, []).append(a.name)
    if any(len(producers.get(lit, [])) != 1 for lit in goals):
        reasons.append('Each goal must have exactly one producer; alternative actions cannot be allocated as mandatory jobs')
    resources = [a.resources for a in actions]
    exclusive = bool(resources and resources[0] and len(resources[0]) == 1
                     and all(r == resources[0] for r in resources))
    if any(resources) and not exclusive:
        reasons.append('MRTA adapter supports either no resources or one shared exclusive resource')
    if reasons:
        return None, list(dict.fromkeys(reasons))
    deadlines = {a.name: min([model.deadline, a.latest_end] +
                            [g.deadline for g in model.initial.goals
                             if set(g.conditions).intersection(a.end_effects)]) for a in actions}
    return (actions, deadlines, 1 if exclusive else len(actions)), []


def support(name, parsed, files):
    model, events, _, _, _ = parsed
    reasons = []
    if name == 'modular_printers':
        return 'unimplemented', ['Held under the prior instruction: no verified original GitHub implementation']
    if getattr(model,'sensing_actions',None):
        return 'unsupported', ['Current baseline adapter does not implement observation branches/belief handling for temporal-sensing-1']
    if name == 'tp_mcts' and 'scenario' in files:
        reasons.append('Original TP-MCTS entry accepts the PDDL/config bundle, not runtime event/cleanup scenarios')
    if name == 'pdts_ipdts' and stochastic(model):
        reasons.append('PDTS state-graph adapter requires deterministic effects; no outcome determinization is applied')
    if name == 'mrta':
        _, reasons = independent_jobs(model, events)
    return ('unsupported', reasons) if reasons else ('supported', [])


def record(name, parsed, files, hashes):
    state, reasons = support(name, parsed, files)
    return dict(algorithm=NAMES[name], scenario=parsed[-1], input_sha256=hashes,
                inputs={k: str(v) for k, v in files.items()}, support=state,
                reasons=reasons, status='input_validated' if state == 'supported' else state,
                success=None, failure='', time=None, decisions=0, interruptions=0,
                search_seconds=0.0, execution_model='input-validation-only',
                observation_model=getattr(parsed[0],'observation_model','fully-observed'), duration_model='fixed')
