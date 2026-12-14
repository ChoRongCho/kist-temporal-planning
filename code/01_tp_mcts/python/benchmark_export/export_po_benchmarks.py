"""논문 벤치마크 데이터의 확률 전이를 보존하면서 PO 입력을 생성한다."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import hashlib
import json
import yaml
from ..model_input.bundle_adapter import Bundle, sections
from .export_paper_fo import MACHINE_OPERATIONS
from ..model_input.pddl_adapter import typed

ROOT=Path(__file__).resolve().parents[3]


def expression(tokens,value=True,binding=None):
    binding=binding or {}
    text='('+' '.join(binding.get(x,x) for x in tokens)+')'
    return text if value else '(not '+text+')'


def probability_outcomes(groups,binding):
    # 독립적인 효과 그룹마다 하나의 공통 균등 난수를 사용한다.
    # 누적 확률의 경계로 구간을 나누면 상태별로 달라지는 outcome 확률도 보존된다.
    distributions=[]
    for group in groups:
        cuts={Fraction(0),Fraction(1)}
        for case in group['cases']:
            total=Fraction(0)
            for outcome in case['outcomes']:
                total+=Fraction(str(outcome['probability'])).limit_denominator(10**9)
                cuts.add(total)
            if total not in (0,1):
                raise ValueError('Invalid source probability table')
        cuts=sorted(cuts)
        options=[]
        for low,high in zip(cuts,cuts[1:]):
            if low==high:
                continue
            midpoint=(low+high)/2
            effects=[]
            for case in group['cases']:
                selected=None
                total=Fraction(0)
                for outcome in case['outcomes']:
                    total+=Fraction(str(outcome['probability'])).limit_denominator(10**9)
                    if midpoint<total:
                        selected=outcome
                        break
                if selected is None:
                    continue
                guards=[expression(x['atom'],x['value'],binding) for x in case['when']]
                guard=guards[0] if len(guards)==1 else '(and '+' '.join(guards)+')'
                for e in selected['effects']:
                    effect=expression(e['atom'],e['value'],binding)
                    effects.append('(when '+guard+' '+effect+')' if guards else effect)
            options.append((high-low,effects))
        distributions.append(options)
    if not distributions:
        return [dict(name='completed',probability=1,effects=[])]
    result=[]
    for options in product(*distributions):
        probability=Fraction(1)
        effects=[]
        for p,es in options:
            probability*=p
            effects+=es
        result.append(dict(name='outcome_'+str(len(result)+1),probability=str(probability),effects=effects))
    return result


def build_family(name,sources):
    destination=ROOT/'benchmark'/dict(machine_shop_po='03_pomdp/05_machine_shop',
                                     prob_match_cellar_po='03_pomdp/06_prob_match_cellar')[name]
    (destination/'instance').mkdir(parents=True,exist_ok=True)
    common=None
    provenance=[]
    for index,source_name in enumerate(sources,1):
        source=ROOT/'code/data/paper'/source_name
        b=Bundle(source/'domain.pddl',source/'problem.pddl',source/'config.json')
        _,_,templates=sections(source/'domain.pddl','domain',{':requirements',':types',':constants',':predicates',':action',':durative-action'})
        categories={t:t.removeprefix('type-') for t in b.types}
        predicates={n:list(params) for n,params in b.predicates.items()}
        predicates.update({c:['?o'] for c in categories.values()})
        actions={}
        allowed=[]
        for schema,node in templates.items():
            fields=dict(zip(node[2::2],node[3::2]))
            parameters=dict(typed(fields[':parameters']))
            defs=[(n,a) for n,a in b.actions.items() if a['schema']==schema]
            if not defs:
                continue
            signature=None
            for ground_name,a in defs:
                if a['kind']!='durative':
                    raise ValueError('Selected families must have positive durative actions')
                reverse={obj:param for param,obj in zip(parameters,a['arguments'])}
                conditions={phase:[expression(f,v,reverse) for f,v in a['conditions'].get(old,[])]
                            for phase,old in [('at_start','start'),('over_all','overall'),('at_end','end')]}
                conditions['at_start']=[f'({categories[t]} {p})' for p,t in parameters.items()]+conditions['at_start']
                guard='allowed-'+schema
                predicates[guard]=list(parameters)
                conditions['at_start'].append('('+guard+(' '+' '.join(parameters) if parameters else '')+')')
                allowed.append('('+guard+(' '+' '.join(a['arguments']) if a['arguments'] else '')+')')
                effects={phase:[expression(f,v,reverse) for f,v in a['effects'].get(old,[])]
                         for phase,old in [('at_start','start'),('at_end','end')]}
                outcomes=probability_outcomes(b.config.get('actions',{}).get(ground_name,{}).get('probabilistic_effects',[]),reverse)
                definition=dict(parameters=list(parameters),duration=a['duration'],conditions=conditions,effects=effects,
                                transition=dict(timing='at_end',observe_outcome=False,outcomes=outcomes))
                if signature is not None and signature!=definition:
                    raise ValueError('Grounded source semantics differ within schema '+schema)
                signature=definition
            actions[schema]=signature
        if name=='machine_shop_po':
            predicates['operation-idle']=['?machine']
            for schema in MACHINE_OPERATIONS:
                actions[schema]['conditions']['at_start'].append('(operation-idle ?machine)')
                actions[schema]['effects']['at_start'].append('(not (operation-idle ?machine))')
                actions[schema]['effects']['at_end'].append('(operation-idle ?machine)')
            predicates['inspection-idle']=[]
            pose=[dict(timing='at_end',model='exact_boolean_values',quantified_parameters={'?op':'piece','?om':'machine'},fluents=['(at ?op ?om)','(on ?op ?om)']),
                  dict(timing='at_end',model='exact_boolean_values',quantified_parameters={'?om':'machine'},fluents=['(free ?om)'])]
            for a in actions.values():
                a['observation']=pose
            actions['inspect_piece']=dict(parameters=['?p','?m'],duration=1,
                conditions=dict(at_start=['(piece ?p)','(machine ?m)','(at ?p ?m)'],over_all=['(at ?p ?m)'],at_end=[]),
                effects=dict(at_start=[],at_end=[]),transition=dict(timing='at_end',observe_outcome=False,outcomes=[dict(name='measured',probability=1,effects=[])]),
                observation=dict(timing='at_end',model='exact_boolean_values',fluents=['(shaped ?p)','(painted ?p)','(smooth ?p)','(polished ?p)']))
            actions['inspect_machine']=dict(parameters=['?m'],duration=1,
                conditions=dict(at_start=['(machine ?m)'],over_all=[],at_end=[]),effects=dict(at_start=[],at_end=[]),
                transition=dict(timing='at_end',observe_outcome=False,outcomes=[dict(name='measured',probability=1,effects=[])]),
                observation=dict(timing='at_end',model='exact_boolean_values',fluents=['(hasimmersion ?m)','(free ?m)']))
            for inspection in ('inspect_piece','inspect_machine'):
                actions[inspection]['conditions']['at_start'].append('(inspection-idle)')
                actions[inspection]['effects']['at_start'].append('(not (inspection-idle))')
                actions[inspection]['effects']['at_end'].append('(inspection-idle)')
        else:
            actions['inspect_fuse']=dict(parameters=['?f','?m'],duration=1,
                conditions=dict(at_start=['(fuse ?f)','(match ?m)','(handfree ?m)'],over_all=['(light ?m)'],at_end=[]),
                effects=dict(at_start=['(not (handfree ?m))'],at_end=['(handfree ?m)']),
                transition=dict(timing='at_end',observe_outcome=False,outcomes=[dict(name='measured',probability=1,effects=[])]),
                observation=dict(timing='at_end',model='exact_boolean_values',fluents=['(mended ?f)']))
        domain=dict(format='temporal-po-v1',name=name.replace('_','-'),time_unit='second',transition_model='categorical',
                    categories=list(categories.values()),execution_semantics=dict(endpoint_policy='finish_then_start',independent_events='simultaneous',goal_requires_idle=False),
                    reward_model=dict(default=0,failure_penalty=-100),predicates=predicates,numeric_fluents={},actions=actions)
        if common is None:
            common=domain
        elif common!=domain:
            raise ValueError('Family definition depends on instance '+source_name)
        initial=[expression(f,v) for f,v in b.initial if v]
        initial += ['('+categories[t]+' '+o+')' for o,t in b.objects.items()]+allowed
        if name=='machine_shop_po':
            initial += [f'(operation-idle {o})' for o,t in b.objects.items() if categories[t]=='machine']
            initial.append('(inspection-idle)')
        goals=[expression(f) for f in b.goals]
        problem=dict(format='temporal-po-v1',name=domain['name']+'-p'+str(index),domain=domain['name'],objects=list(b.objects),
                     initial_state=dict(public_facts=list(dict.fromkeys(initial)),hidden_facts=[],numeric_values={}),
                     initial_belief=dict(independent_groups=[]),
                     timed_initial_literals=[],goal=goals,
                     goal_deadlines=[dict(name='paper-goal',time=b.config['deadline'],condition='(and '+' '.join(goals)+')')],
                     reward_milestones=[dict(name=expression(f),condition=expression(f),reward=10) for f in b.goals])
        (destination/'instance'/f'p{index}.yaml').write_text('# Initial world is known. Processing/repair outcomes are hidden until inspection; physical probabilities and durations are from the paper bundle.\n'+yaml.safe_dump(problem,allow_unicode=True,sort_keys=False))
        provenance.append(dict(instance='p'+str(index),paper_bundle=source_name,deadline=b.config['deadline'],
                               source_sha256={f:hashlib.sha256((source/f).read_bytes()).hexdigest() for f in ('domain.pddl','problem.pddl','config.json')}))
    (destination/'domain.yaml').write_text('# PO adaptation of TP-MCTS paper benchmark; untyped parameters use category predicates.\n'+yaml.safe_dump(common,allow_unicode=True,sort_keys=False))
    changes=['physical actions/probabilities/durations and allowed groundings preserved',
                 'physical outcomes are not reported; exact one-second inspection actions added',
                 'initial state remains known; partial observability develops after stochastic work',
                 'original inclusive deadline enforced by goal_deadlines; final goal facts remain unchanged',
                 'terminal state is declared when goals hold, even if a background light is still burning, matching original MDP.is_terminal',
                 'intermediate goals receive +10 once; constraint failure -100']
    if name=='machine_shop_po':
        changes.append('A machine runs at most one machining operation at a time.')
    (destination/'provenance.json').write_text(json.dumps(dict(source_commit='b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239',
        changes=changes,instances=provenance),indent=2)+'\n')
    return len(provenance)


def main():
    print('machine_shop_po:',build_family('machine_shop_po',['07_machine_shop_2','08_machine_shop_3','09_machine_shop_4']))
    print('prob_match_cellar_po:',build_family('prob_match_cellar_po',[f'{20+i:02d}_prob_match_cellar_{i}' for i in range(1,6)]))

if __name__=='__main__':
    main()
