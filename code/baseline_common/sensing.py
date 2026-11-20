"""Public sensing specification and private execution of fixed hidden labels.

No probability distribution or belief planner is supplied by this module.
Ordinary deterministic rollouts must not silently omit an observation result.
"""
from dataclasses import dataclass
import importlib
from pathlib import Path
import sys
import types

from baseline_runtime.input import build, fields, literals, read_json
from baseline_runtime.model import Model, World, assign


class ObservationRequired(ValueError):
    pass


@dataclass(frozen=True)
class SensingAction:
    sensor: str
    target: str
    outcomes: tuple
    members: tuple = ()

    @property
    def targets(self):
        return self.members or (self.target,)

    def effects(self, result, target=None):
        if target is None:
            if len(self.targets) != 1:
                raise ValueError('A batch observation requires a member target')
            target = self.targets[0]
        if target not in self.targets:
            raise ValueError('Target is outside the sensing scope')
        for label,effects in self.outcomes:
            if label == result:
                return tuple((' '.join(target if token == '?t' else token for token in name.split()),value)
                             for name,value in effects)
        raise ValueError('Unknown observation result: '+str(result))


class SensingModel(Model):
    observation_model = 'partial-fixed-state-perfect-sensing'

    def _effects(self, facts, action, phase, rng, picker=None):
        if phase == 'end' and action.name in self.sensing_actions:
            raise ObservationRequired('An observation branch is required to predict '+action.name)
        return super()._effects(facts,action,phase,rng,picker)


def load_bundle(domain, problem, config):
    cfg = read_json(config)
    fields(cfg,{'format','deadline','groundings','sensing'}, {'format','deadline','groundings','sensing'})
    if cfg['format'] != 'temporal-sensing-1':
        raise ValueError('Expected temporal-sensing-1')
    package = '_baseline_pddl'
    if package not in sys.modules:
        mod = types.ModuleType(package)
        mod.__path__ = [str(Path(__file__).resolve().parents[1]/'reference/00_changmin/scripts/input')]
        sys.modules[package] = mod
    parse = importlib.import_module(package+'.pddl').pddl_spec
    spec = parse(domain,problem,cfg['deadline'],cfg['groundings'])
    actions = []
    for a in spec['actions']:
        a = dict(a)
        a.pop('kind')
        a.setdefault('duration',0)
        actions.append(a)
    parsed = build(dict(name=spec['name'],deadline=spec['deadline'],initial=spec['initial'],actions=actions,
                        goals=[dict(name=' '.join(g),conditions=[dict(atom=g,value=True)]) for g in spec['goals']]))
    base,events,methods,task,name = parsed
    model = SensingModel(list(base.actions.values()),base.initial.facts,base.initial.goals,base.deadline)
    model.sensing_actions = {}
    predicates = {p['name']:p for p in spec['fluents']}
    if not isinstance(cfg['sensing'],dict) or not cfg['sensing']:
        raise ValueError('sensing must map action templates to possible observation outcomes')
    used = set()
    for g in cfg['groundings']:
        if g['action'] not in cfg['sensing']:
            continue
        definition = cfg['sensing'][g['action']]
        fields(definition,{'outcomes','members','members_from'},{'outcomes'})
        outcomes = definition['outcomes']
        if not isinstance(outcomes,dict) or len(outcomes) < 2 or not g['arguments']:
            raise ValueError('Sensing actions need a target and at least two possible labels')
        target = g['arguments'][0]
        members = definition.get('members')
        relation = definition.get('members_from')
        if relation is not None:
            if members is not None or relation not in predicates or len(predicates[relation]['parameters']) != 2:
                raise ValueError('members_from requires a declared binary membership predicate')
            related = [item['atom'][1] for item in spec['initial']
                       if item['value'] and len(item['atom']) == 3
                       and item['atom'][0] == relation and item['atom'][2] == target]
            members = {target:related}
        if members is not None:
            if not isinstance(members,dict) or target not in members:
                raise ValueError('Batch sensing needs a member list for each grounded scope')
            members = members[target]
            if (not isinstance(members,list) or not members or len(set(members)) != len(members)
                    or any(t not in spec['objects'] for t in members)):
                raise ValueError('Batch sensing members must be distinct declared objects')
        targets = members if members is not None else [target]
        cases = []
        for label,effects in outcomes.items():
            if not isinstance(label,str) or not label:
                raise ValueError('Observation labels must be nonempty strings')
            grounded = []
            if not isinstance(effects,list):
                raise ValueError('Observation effects must be a list')
            for effect in effects:
                fields(effect,{'atom','value'},{'atom','value'})
                atom = effect['atom']
                if (not isinstance(atom,list) or not atom or not all(isinstance(x,str) for x in atom)
                        or atom[0] not in predicates):
                    raise ValueError('Observation effects must use declared predicates')
                parameter_types = list(predicates[atom[0]]['parameters'].values())
                if len(parameter_types) != len(atom)-1:
                    raise ValueError('Observation predicate arity mismatch')
                for member in targets:
                    for token,expected in zip(atom[1:],parameter_types):
                        obj = member if token == '?t' else token
                        if obj not in spec['objects'] or (expected != 'object' and spec['objects'][obj] != expected):
                            raise ValueError('Observation predicate argument type mismatch')
                grounded.append(dict(atom=atom,value=effect['value']))
            cases.append((label,literals(grounded)))
        model.sensing_actions[g['name']] = SensingAction(g['action'],target,tuple(cases),tuple(members or ()))
        used.add(g['action'])
    if used != set(cfg['sensing']):
        raise ValueError('Every sensing template must have an explicit grounding')
    return model,events,methods,task,name


def load_environment(path, model):
    data = read_json(path)
    fields(data,{'format','name','tomatoes'},{'format','tomatoes'})
    if data['format'] != 'fixed-sensing-environment-1' or not isinstance(data['tomatoes'],dict):
        raise ValueError('Expected fixed-sensing-environment-1')
    targets = {t for a in model.sensing_actions.values() for t in a.targets}
    if set(data['tomatoes']) != targets:
        raise ValueError('Environment must give labels for exactly the sensing targets')
    for target,labels in data['tomatoes'].items():
        sensors = {a.sensor for a in model.sensing_actions.values() if target in a.targets}
        if not isinstance(labels,dict) or set(labels) != sensors:
            raise ValueError('Environment must provide every sensor result for '+target)
        for action in model.sensing_actions.values():
            if target in action.targets:
                action.effects(labels[action.sensor],target)
    return data


@dataclass(frozen=True)
class Observation:
    time: float
    action: str
    target: str
    sensor: str
    result: str


@dataclass(frozen=True)
class SensingTransition:
    state: object
    outcomes: tuple = ()
    events: tuple = ()
    observations: tuple = ()


class _ExecutionModel(Model):
    def __init__(self, public, environment):
        super().__init__(list(public.actions.values()),public.initial.facts,public.initial.goals,
                         public.deadline,safety=public.safety,tick=public.tick,
                         finish_at_deadline=public.finish_at_deadline)
        self._sensing = public.sensing_actions
        self._labels = {t:dict(labels) for t,labels in environment['tomatoes'].items()}
        self.emitted = []

    def _effects(self, facts, action, phase, rng, picker=None):
        facts,records = super()._effects(facts,action,phase,rng,picker)
        if phase == 'end' and action.name in self._sensing:
            sensing = self._sensing[action.name]
            for target in sensing.targets:
                result = self._labels[target][sensing.sensor]
                facts = assign(facts,sensing.effects(result,target))
                self.emitted.append((action.name,target,sensing.sensor,result))
        return facts,records


class SensingWorld(World):
    """Pass only public_model and state to a policy, never this private world."""
    def __init__(self, public_model, environment, seed=0):
        self.public_model = public_model
        super().__init__(_ExecutionModel(public_model,environment),seed=seed)
        self.observations = []

    def apply(self, choice):
        self.model.emitted.clear()
        transition = super().apply(choice)
        observations = tuple(Observation(self.state.time,*values) for values in self.model.emitted)
        self.observations.extend(observations)
        return SensingTransition(transition.state,transition.outcomes,transition.events,observations)
