"""Nominal offline PDDL preserving original TP-MCTS execution guards.

Physical outcomes are determinized per guarded case. The unchanged local model
compiler supplies directed start/end exclusions, including same-action reentry.
Ground operation bindings and scalar counters avoid auxiliary object expansion.
"""
from fractions import Fraction
from itertools import product
from pathlib import Path
import hashlib
import json

from .bundle_adapter import Bundle
from .export_paper_fo import MACHINE_OPERATIONS
from .pddl_adapter import typed
from .model_compiler import load_model_compiler

ROOT=Path(__file__).resolve().parents[3]
FAMILIES={
    '05_machine_shop':('07_machine_shop_2','08_machine_shop_3','09_machine_shop_4'),
    '06_prob_match_cellar':tuple(f'{20+i:02d}_prob_match_cellar_{i}' for i in range(1,6)),
}


def expr(atom,value=True,binding=None):
    binding=binding or {}
    text='('+' '.join(binding.get(x,x) for x in atom)+')'
    return text if value else '(not '+text+')'


def conjunction(terms):
    return '(and'+(' '+' '.join(dict.fromkeys(terms)) if terms else '')+')'


def counter(name):
    return 'running-'+name


def original_execution_guards(bundle):
    _,convert=load_model_compiler()
    compiled=convert(bundle.to_tp_mcts()).converted_problem
    restored={bundle.restore('actions',name):name for name in bundle.actions}
    result={phase:{name:[] for name in bundle.actions} for phase in ('start','end')}
    for action in compiled.actions:
        kind=type(action).__name__
        if kind not in ('InstantaneousStartAction','InstantaneousEndAction'):continue
        phase='start' if kind=='InstantaneousStartAction' else 'end'
        target=restored[action.name.removeprefix(phase+'_')]
        for fact in action.neg_preconditions:
            if fact.fluent().name=='inExecution':
                result[phase][target].append(restored[fact.args[0].object().name.removeprefix('start-')])
        result[phase][target].sort()
    return result


def render_instance(b, guards, operations, domain_name, problem_name, choose, *, machine_shop=False):
    """Render one deterministic outcome per guard using the offline benchmark encoding."""
    actions = {}
    categories={t:t.removeprefix('type-') for t in b.types}
    predicates={name:list(params) for name,params in b.predicates.items()}
    predicates.update({c:['?o'] for c in categories.values()})
    if machine_shop: predicates['operation-idle'] = ['?machine']
    complements={term['atom'][0] for value in b.config.get('actions',{}).values()
        for group in value.get('probabilistic_effects',[]) for case in group['cases']
        for term in case['when'] if not term['value']}
    for name in complements:predicates['not-'+name]=list(b.predicates[name])
    def physical_effect(f,value,binding):
        result=[expr(f,value,binding)]
        if f[0] in complements:result.append(expr(('not-'+f[0],*f[1:]),not value,binding))
        return result
    allowed=[];selected=[]
    for schema,node in b.templates.items():
        fields=dict(zip(node[2::2],node[3::2]));parameters=dict(typed(fields[':parameters']))
        for name,a in b.actions.items():
            if a['schema']!=schema:continue
            if a['kind']!='durative':raise ValueError('Expected fixed durative action')
            binding={obj:param for param,obj in zip(parameters,a['arguments'])}
            groups=b.config.get('actions',{}).get(name,{}).get('probabilistic_effects',[])
            combinations=list(product(*(group['cases'] for group in groups)))
            for i,combination in enumerate(combinations,1):
                variant=name+(f'__case{i}' if len(combinations)>1 else '')
                predicate='allowed-'+variant
                predicates[predicate]=list(parameters)
                allowed.append(expr((predicate,*a['arguments'])))
                conditions={phase:[expr(f,v,binding) for f,v in a['conditions'].get(stage,[])]
                    for phase,stage in [('start','start'),('all','overall'),('end','end')]}
                conditions['start']=[expr((categories[t],p)) for p,t in parameters.items()]+conditions['start']
                conditions['start'] += [expr((predicate,*parameters)),f'(= ({counter(name)}) 0)']
                conditions['end'].append(f'(= ({counter(name)}) 1)')
                for phase in guards:
                    conditions[phase] += [f'(= ({counter(owner)}) 0)' for owner in sorted(guards[phase][name])]
                effects={phase:[e for f,v in a['effects'].get(phase,[]) for e in physical_effect(f,v,binding)]
                         for phase in ('start','end')}
                if machine_shop and schema in MACHINE_OPERATIONS:
                    conditions['start'].append('(operation-idle ?machine)')
                    effects['start'].append('(not (operation-idle ?machine))')
                    effects['end'].append('(operation-idle ?machine)')
                effects['start'].append(f'(increase ({counter(name)}) 1)')
                effects['end'].append(f'(decrease ({counter(name)}) 1)')
                choices=[]
                for group, case in enumerate(combination):
                    # Source guards are evaluated at the END, not at start.
                    conditions['end'] += [expr(term['atom'],True,binding) if term['value'] else
                        expr(('not-'+term['atom'][0],*term['atom'][1:]),True,binding) for term in case['when']]
                    outcome=choose(name, group, case)
                    effects['end'] += [term for e in outcome['effects'] for term in physical_effect(e['atom'],e['value'],binding)]
                    choices.append(dict(when=case['when'],probability=outcome['probability'],effects=outcome['effects']))
                tc=[f'(at {phase} {e})' for phase in ('start','end') for e in conditions[phase]]
                tc += [f'(over all {e})' for e in conditions['all']]
                te=[f'(at {phase} {e})' for phase in ('start','end') for e in effects[phase]]
                definition='\n'.join([f'  (:durative-action {variant}',
                    f'    :parameters ({" ".join(parameters)})',f'    :duration (= ?duration {a["duration"]})',
                    f'    :condition {conjunction(tc)}',f'    :effect {conjunction(te)})'])
                if variant in actions and actions[variant]!=definition:
                    raise ValueError('Instance-dependent action: '+variant)
                actions[variant]=definition
                selected.append(dict(source_action=name,variant=variant,choices=choices))
    initial=[expr(f,v) for f,v in b.initial]
    positive_initial={f for f,v in b.initial if v}
    for predicate in sorted(complements):
        pools=[[o for o,t in b.objects.items() if typ=='object' or t==typ]
               for typ in b.predicates[predicate].values()]
        initial += [expr(('not-'+predicate,*args)) for args in product(*pools)
                    if (predicate,*args) not in positive_initial]
    initial += [expr((categories[t],o)) for o,t in b.objects.items()]+allowed
    if machine_shop:
        initial += [expr(('operation-idle', o)) for o,t in b.objects.items() if categories[t] == 'machine']
    initial += [f'(= ({counter(name)}) 0)' for name in operations]
    goals=conjunction([expr(f) for f in b.goals])
    problem='\n'.join([f'(define (problem {problem_name})',f'  (:domain {domain_name})',
        '  (:objects '+' '.join(b.objects)+')','  (:init '+' '.join(dict.fromkeys(initial))+')',
        f'  (:goal {goals})',f'  (:constraints (within {b.config["deadline"]} {goals}))',
        '  (:metric minimize (total-time))',')',''])
    return predicates, actions, problem, selected


def render_domain(domain_name, all_predicates, operations, actions):
    predicates='\n'.join('    '+expr((name,*params)) for name,params in all_predicates.items())
    functions=' '.join('('+counter(name)+')' for name in operations)
    return '\n'.join([
        f'(define (domain {domain_name})',
        '  (:requirements :strips :durative-actions :negative-preconditions :constraints :fluents)',
        '  (:predicates',predicates,'  )',f'  (:functions {functions})',*actions.values(),')',''])


def most_likely(name, group, case):
    return max(case['outcomes'], key=lambda outcome: Fraction(str(outcome['probability'])))


def build_family(folder,sources):
    destination=ROOT/'benchmark/01_offline'/folder
    (destination/'instance').mkdir(parents=True,exist_ok=True)
    bundles=[]
    guards={phase:{} for phase in ('start','end')}
    operations=[]
    for source_name in sources:
        source=ROOT/'code/data/paper'/source_name
        b=Bundle(source/'domain.pddl',source/'problem.pddl',source/'config.json')
        g=original_execution_guards(b)
        bundles.append((source_name,source,b,g))
        for name in b.actions:
            if name not in operations:operations.append(name)
            for phase in guards:guards[phase].setdefault(name,set()).update(g[phase][name])
    # A common domain can contain inactive ground operations. Their binding
    # predicates are absent and their counters stay zero in smaller instances.
    # Check that unioning declarations adds no exclusion between active ones.
    for _,_,b,g in bundles:
        for phase in guards:
            for target in b.actions:
                if guards[phase][target].intersection(b.actions)!=set(g[phase][target]):
                    raise ValueError('Incompatible family execution guards: '+target)
    domain_name=folder[3:].replace('_','-')+'-offline'
    actions={};provenance=[]
    all_predicates=None
    machine_shop = folder == '05_machine_shop'
    for index,(source_name,source,b,g) in enumerate(bundles,1):
        predicates, definitions, problem, selected = render_instance(
            b, guards, operations, domain_name, f'{domain_name}-p{index}', most_likely, machine_shop=machine_shop)
        for name, definition in definitions.items():
            if name in actions and actions[name] != definition:
                raise ValueError('Instance-dependent action: '+name)
            actions[name] = definition
        if all_predicates is None:all_predicates={}
        for name,params in predicates.items():
            if name in all_predicates and all_predicates[name]!=params:raise ValueError('Predicate arity changed')
            all_predicates[name]=params
        (destination/'instance'/f'p{index}.pddl').write_text(problem)
        provenance.append(dict(instance=f'p{index}',paper_bundle=source_name,deadline=b.config['deadline'],
            source_sha256={n:hashlib.sha256((source/n).read_bytes()).hexdigest() for n in ('domain.pddl','problem.pddl','config.json')},
            selected_outcomes=selected,execution_guards=g))
    comment = '; Nominal effects, original execution exclusions, and per-machine machining exclusion.' if machine_shop else \
              '; Nominal outcomes plus unchanged original compiler execution exclusions.'
    domain = comment + '\n' + render_domain(domain_name, all_predicates, operations, actions)
    (destination/'domain.pddl').write_text(domain)
    provenance_data = dict(
        policy='maximum_probability_outcome_per_guarded_case; first source outcome breaks ties',
        preservation='physical objects, allowed groundings, deterministic effects, guarded-case end conditions, fixed durations, goals, deadlines, original start/end inExecution exclusions',
        representation='ground-operation bindings, scalar execution counters, untyped category predicates, Boolean complements; no extra physical objects or scheduling policy',
        instances=provenance)
    if machine_shop: provenance_data['added_constraint'] = 'A machine runs at most one machining operation at a time.'
    (destination/'provenance.json').write_text(json.dumps(provenance_data,indent=2)+'\n')
    return len(provenance)


def main():
    for folder,sources in FAMILIES.items():print(folder,build_family(folder,sources))


if __name__=='__main__':main()
