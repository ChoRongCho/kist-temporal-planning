"""Check nominal offline effects against the original guarded probability tables."""
from fractions import Fraction
from pathlib import Path
import json
import sys
import unittest

BASE=Path(__file__).resolve().parents[2]
ROOT=BASE.parents[1]
sys.path.insert(0,str(BASE))
from python.benchmark_export.export_offline_paper import FAMILIES
from python.benchmark_export.export_paper_fo import MACHINE_OPERATIONS
from python.model_input.bundle_adapter import Bundle
from python.model_input.pddl_adapter import sexpr,timed,literal,conjunction
from python.model_input.model_compiler import load_model_compiler


class OfflinePaperExportTest(unittest.TestCase):
    def test_original_nominal_effects_durations_guards_and_goals_are_preserved(self):
        for folder,sources in FAMILIES.items():
            target=ROOT/'benchmark/01_offline'/folder
            domain=sexpr(target/'domain.pddl')
            self.assertFalse(any(n[0]==':types' for n in domain[2:]))
            actions={n[1]:dict(zip(n[2::2],n[3::2])) for n in domain[2:] if n[0]==':durative-action'}
            for i,name in enumerate(sources,1):
                source=ROOT/'code/data/paper'/name
                bundle=Bundle(source/'domain.pddl',source/'problem.pddl',source/'config.json')
                problem=sexpr(target/f'instance/p{i}.pddl')
                sections={n[0]:n[1:] for n in problem[2:]}
                self.assertNotIn('-',sections[':objects'])
                initial=dict(literal(n) for n in sections[':init'] if n[0]!='=')
                self.assertEqual(sections[':goal'][0],['and',*[list(g) for g in bundle.goals]])
                self.assertEqual(sections[':constraints'][0],['within',str(bundle.config['deadline']),sections[':goal'][0]])
                provenance=json.loads((target/'provenance.json').read_text())['instances'][i-1]
                for row in provenance['selected_outcomes']:
                    original=bundle.actions[row['source_action']]
                    definition=actions[row['variant']]
                    binding=dict(zip(definition[':parameters'],original['arguments']))
                    def sub(node):return [sub(v) for v in node] if isinstance(node,list) else binding.get(node,node)
                    def physical_timed(node):
                        result={'start':[],'overall':[],'end':[]}
                        for term in conjunction(sub(node)):
                            phase='overall' if term[:2]==['over','all'] else term[1]
                            if term[2][0] in ('forall','=','<=','increase','decrease'):continue
                            result[phase].append(literal(term[2]))
                        return result
                    effects=physical_timed(definition[':effect'])
                    conditions=physical_timed(definition[':condition'])
                    self.assertEqual(int(definition[':duration'][2]),original['duration'])
                    expected={stage:set(original['effects'].get(stage,[])) for stage in ('start','end')}
                    if folder == '05_machine_shop' and original['schema'] in MACHINE_OPERATIONS:
                        lock = ('operation-idle', original['arguments'][-1])
                        self.assertIn((lock, True), conditions['start'])
                        self.assertTrue(initial[lock])
                        expected['start'].add((lock, False))
                        expected['end'].add((lock, True))
                    groups=bundle.config.get('actions',{}).get(row['source_action'],{}).get('probabilistic_effects',[])
                    self.assertEqual(len(row['choices']),len(groups))
                    for choice,group in zip(row['choices'],groups):
                        case=next(c for c in group['cases'] if c['when']==choice['when'])
                        nominal=max(case['outcomes'],key=lambda o:Fraction(str(o['probability'])))
                        self.assertEqual(choice['effects'],nominal['effects'])
                        expected['end'].update((tuple(e['atom']),e['value']) for e in nominal['effects'])
                        for guard in case['when']:
                            f=tuple(guard['atom']);term=(f,True) if guard['value'] else (('not-'+f[0],*f[1:]),True)
                            self.assertIn(term,conditions['end'])
                    for stage in ('start','end'):
                        physical={(f,v) for f,v in effects[stage] if not f[0].startswith('not-')}
                        self.assertEqual(physical,expected[stage])
                        for f,v in physical:
                            if f[0]=='on':self.assertIn((('not-on',*f[1:]),not v),effects[stage])
                    for phase,terms in original['conditions'].items():
                        self.assertTrue(set(terms)<=set(conditions[phase]))
                    allowed=[f for f,v in conditions['start'] if f[0].startswith('allowed-') and v]
                    self.assertEqual(len(allowed),1);self.assertTrue(initial[allowed[0]])

    def test_execution_guards_match_original_compiler_for_all_sources(self):
        _,convert=load_model_compiler()
        for folder,sources in FAMILIES.items():
            d=sexpr(ROOT/'benchmark/01_offline'/folder/'domain.pddl')
            definitions={n[1]:dict(zip(n[2::2],n[3::2])) for n in d[2:] if n[0]==':durative-action'}
            provenance=json.loads((ROOT/'benchmark/01_offline'/folder/'provenance.json').read_text())
            for i,name in enumerate(sources,1):
                source=ROOT/'code/data/paper'/name
                b=Bundle(source/'domain.pddl',source/'problem.pddl',source/'config.json')
                compiled=convert(b.to_tp_mcts()).converted_problem
                reverse={b.restore('actions',n):n for n in b.actions}
                p=sexpr(ROOT/'benchmark/01_offline'/folder/f'instance/p{i}.pddl')
                initial=next(s[1:] for s in p if isinstance(s,list) and s[0]==':init')
                numbers={tuple(n[1]):int(n[2]) for n in initial if n[0]=='='}
                variants={name:[] for name in b.actions}
                for row in provenance['instances'][i-1]['selected_outcomes']:variants[row['source_action']].append(row['variant'])
                for action in compiled.actions:
                    kind=type(action).__name__
                    if kind not in ('InstantaneousStartAction','InstantaneousEndAction'):continue
                    phase='start' if kind=='InstantaneousStartAction' else 'end'
                    target=reverse[action.name.removeprefix(phase+'_')]
                    expected={reverse[f.args[0].object().name.removeprefix('start-')]
                              for f in action.neg_preconditions if f.fluent().name=='inExecution'}
                    for variant in variants[target]:
                        conditions=conjunction(definitions[variant][':condition'])
                        actual={c[2][1][0].removeprefix('running-') for c in conditions
                            if c[:2]==['at',phase] and c[2][0]=='=' and c[2][2]=='0'
                            and c[2][1][0].startswith('running-')}
                        self.assertEqual(actual.intersection(b.actions),expected)
                        if phase=='start':self.assertIn(target,actual)
                        else:self.assertIn(['at','end',['=',['running-'+target],'1']],conditions)
                    for other in b.actions:self.assertEqual(numbers[('running-'+other,)],0)


if __name__=='__main__':unittest.main()
