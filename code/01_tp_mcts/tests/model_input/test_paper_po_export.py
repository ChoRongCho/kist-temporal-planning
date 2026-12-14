"""Compare exported PO physics against paper DATA tables, including guarded T."""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
import json
import sys
import unittest

BASE=Path(__file__).resolve().parents[2];ROOT=BASE.parents[1]
sys.path.insert(0,str(BASE))
from tests.support.benchmark_test_support import BENCHMARK_FOLDERS
from python.model_input.bundle_adapter import Bundle
from python.benchmark_export.export_paper_fo import MACHINE_OPERATIONS
from python.model_input.yaml_grounding import compile_yaml,atom


def apply(effects,world):
    before=set(world);add=set();delete=set()
    def holds(e):
        if e[0]=='and':return all(holds(x) for x in e[1:])
        if e[0]=='not':return not holds(e[1])
        return atom(e) in before
    def one(e):
        if e[0]=='when':
            if holds(e[1]):one(e[2])
        elif e[0]=='not':delete.add(atom(e[1]))
        else:add.add(atom(e))
    for e in effects:one(e)
    return frozenset((world-delete)|add)

class PaperExportTest(unittest.TestCase):
    def test_exported_probabilities_effects_durations_and_allowed_bindings_match_sources(self):
        for family in ('machine_shop_po','prob_match_cellar_po'):
            folder=ROOT/'benchmark'/BENCHMARK_FOLDERS[family]
            provenance=json.loads((folder/'provenance.json').read_text())
            for item in provenance['instances']:
                with self.subTest(family=family,instance=item['instance']):
                    source=ROOT/'code/data/paper'/item['paper_bundle']
                    b=Bundle(source/'domain.pddl',source/'problem.pddl',source/'config.json')
                    d=compile_yaml(folder/'domain.yaml',folder/'instance'/(item['instance']+'.yaml'),normalized=True)
                    physical={a['name']:a for a in d['grounded'] if not a['name'].startswith('inspect_')}
                    source_by_name={a['schema']+(' '+' '.join(a['arguments']) if a['arguments'] else ''):(name,a) for name,a in b.actions.items()}
                    self.assertLessEqual(set(physical),set(source_by_name))
                    for name,a in physical.items():
                        source_name,original=source_by_name[name]
                        self.assertEqual(a['duration'],original['duration'])
                        for phase,old in [('at_start','start'),('at_end','end')]:
                            expected=[list(f) if value else ['not',list(f)] for f,value in original['effects'].get(old,[])]
                            if family == 'machine_shop_po' and original['schema'] in MACHINE_OPERATIONS:
                                idle = ['operation-idle', original['arguments'][-1]]
                                self.assertIn(idle, a['conditions']['at_start'])
                                expected.append(['not', idle] if phase == 'at_start' else idle)
                            self.assertEqual(a['effects'][phase],expected)
                        groups=b.config.get('actions',{}).get(source_name,{}).get('probabilistic_effects',[])
                        reads=sorted({tuple(g['atom']) for group in groups for case in group['cases'] for g in case['when']})
                        for bits in product((False,True),repeat=len(reads)):
                            valuation=dict(zip(reads,bits));world={atom(list(f)) for f,v in valuation.items() if v}
                            expected=defaultdict(Fraction)
                            options=[]
                            for group in groups:
                                cases=[c for c in group['cases'] if all(valuation[tuple(g['atom'])]==g['value'] for g in c['when'])]
                                self.assertEqual(len(cases),1)
                                options.append(cases[0]['outcomes'])
                            for outcomes in product(*options):
                                p=Fraction(1);add=set();delete=set()
                                for o in outcomes:
                                    p*=Fraction(str(o['probability'])).limit_denominator(10**9)
                                    for f in o['effects']:(add if f['value'] else delete).add(atom(f['atom']))
                                expected[frozenset((world|add)-delete)]+=p
                            got=defaultdict(Fraction)
                            for o in a['outcomes']:
                                got[apply(o['effects'],world)]+=o['probability']
                            self.assertEqual(dict(got),dict(expected),(name,valuation))
                    self.assertEqual(d['goals'],[list(g) for g in b.goals])
                    self.assertEqual(d['deadlines'][0][1],b.config['deadline'])

if __name__=='__main__':unittest.main()
