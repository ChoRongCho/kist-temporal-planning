"""Audit a completed MDP batch against source models without changing search.

Usage from project root: python3 -B code/01_tp_mcts/tools/audits/audit_mdp_batch.py RUN
The report is written under RUN/audit/summary.json. Uses this implementation
only. Recorded states are evidence, never an action-selection policy.
"""
from pathlib import Path
from itertools import product
from collections import Counter
import hashlib,json,sys

BASE=Path(__file__).resolve().parents[2]
ROOT=BASE.parents[1]
sys.path.insert(0,str(BASE))
from python.model_input.yaml_compiler import YamlInput
from python.validation.yaml_validation import Replay
from python.model_input.yaml_grounding import parse
from python.model_input.bundle_adapter import Bundle
from python.model_input.model_compiler import load_model_compiler,fact_index
from python.model_input.native_format import export_model

FOLDERS=dict(zip(('tomato_fo','butler_fo','barman_fo','cafe_fo','machine_shop_fo','prob_match_cellar_fo'),
 ('01_tomato','02_butler','03_barman','04_cafe','05_machine_shop','06_prob_match_cellar')))

def yaml_check(folder,instance,rows,symbols):
 m=YamlInput(folder/'domain.yaml',folder/'instance'/(instance+'.yaml'));v=Replay(m)
 old=symbols['facts'];patterns=set();starts=Counter();napkin=Counter()
 for original in rows:
  row=dict(original);meta=row['action'];label=meta.get('action',meta['kind'])
  if 'source' in meta:assert m.data['grounded'][meta['source']]['name']==label
  if meta['stage'] in ('start','instant') and meta['kind']=='physical':starts[label]+=1
  if label.startswith('prepare-napkin ') and meta['stage']=='end':
   napkin['completed_attempts']+=1
   napkin['stock_present_before_completion']+=int('(napkin-stocked supply1)' in v.facts)
  row['state']=[m.ids[old[f]] for f in row['state'] if old[f] in m.ids];v.step(row)
  patterns.add(tuple(sorted(v.facts)))
 remaining=['('+' '.join(g)+')' for g in m.data['goals'] if not v.holds(g)]
 milestones={str(x['name']):v.holds(parse(x['condition'])) for x in m.data['problem'].get('reward_milestones',[])}
 return dict(v.report(),pending_physical_actions=[m.data['grounded'][i]['name'] for i in v.pending],
  missing_source_goals=remaining,final_source_milestones=milestones,physical_start_counts=dict(starts),
  distinct_physical_fact_patterns=len(patterns),fact_pattern_note='numeric values, model time and STN excluded',
  napkin_attempts=dict(napkin),checks=['source YAML conditions and effects','positive-probability transition support',
   'outcome-local resource restoration','durations and chronological pending events','source final goals checked, not assumed achieved'])

def paper_check(folder,instance,rows):
 up,convert=load_model_compiler()
 from python.vendor_model.engines.mdp import MDP
 from python.vendor_model.engines.utils import create_init_stn,update_stn
 b=Bundle(folder/'domain.pddl',folder/'instance'/(instance+'.pddl'),folder/'instance'/(instance+'.config.json'))
 p=convert(b.to_tp_mcts()).converted_problem;facts,ids=fact_index(p);mdp=MDP(p,.95)
 state=mdp.initial_state();stn=create_init_stn(mdp);previous=None;names={a.name:a for a in p.actions}
 for row in rows:
  a=names[row['action']];assert a in mdp.legal_actions(state)
  possibilities=[]
  for pe in a.probabilistic_effects:
   outcomes=pe.probability_function(state,None)
   possibilities.append([e for probability,e in outcomes.items() if probability>0] if outcomes else [{}])
  expected={facts[i] for i in row['state']};matched=False
  for combination in product(*possibilities):
   add=set();delete=set()
   for values in combination:
    add.update(f for f,v in values.items() if v);delete.update(f for f,v in values.items() if not v)
   after=(((state.predicates|a.add_effects)-a.del_effects)|add)-delete
   if after==expected:matched=True;break
  assert matched,('transition',row['event'],a.name)
  previous=update_stn(stn,a,previous);stn.fix_action_time(previous,row['applied']['native_time']);assert stn.is_consistent()
  state=up.engines.State(expected);assert mdp.is_terminal(state)==row['terminal']
 return dict(valid=True,events=len(rows),model_time=rows[-1]['applied']['native_time'],goals_satisfied=mdp.is_terminal(state),
  pending_physical_actions=len(stn._potential_end_actions),task_deadline=b.config['deadline'],
  regenerated_native_sha256=hashlib.sha256(export_model(p,discount=.95).encode()).hexdigest(),
  missing_source_goals=[str(f) for f in p.goals-state.predicates],
  checks=['original compiled preconditions/relevance','positive-probability transition support',
   'original STN consistency of every committed prefix','all source goals','original active-action terminal semantics'])

def main():
 run=Path(sys.argv[1]);batch=json.loads((run/'summary.json').read_text());out=run/'audit';out.mkdir(exist_ok=True);results=[]
 for recorded in batch['runs']:
  name=recorded['benchmark'];instance=recorded['instance'];folder=ROOT/'benchmark/02_mdp'/FOLDERS[name]
  hashes={}
  for text,digest in recorded['source_sha256'].items():
   p=ROOT/text.removeprefix('/workspace/');actual=hashlib.sha256(p.read_bytes()).hexdigest();assert actual==digest,text;hashes[str(p.relative_to(ROOT))]=actual
  d=run/name/instance;assert hashlib.sha256((d/'input.native').read_bytes()).hexdigest()==recorded['input_sha256']
  rows=[json.loads(line) for line in (d/'trace.jsonl').read_text().splitlines()];assert len(rows)==recorded['events']
  symbols=json.loads((d/'symbols.json').read_text())
  check=yaml_check(folder,instance,rows,symbols) if name in tuple(FOLDERS)[:4] else paper_check(folder,instance,rows)
  if 'regenerated_native_sha256' in check:assert check['regenerated_native_sha256']==recorded['input_sha256']
  assert check['goals_satisfied']==(recorded['status']=='solved')
  times=[row['choice']['decision_s'] for row in rows if row.get('choice')]
  result=dict(benchmark=name,instance=instance,recorded_status=recorded['status'],wall_seconds=recorded['wall_seconds'],
   decisions=recorded['decisions'],events=recorded['events'],last_confirmed_model_time=recorded['model_time'],
   input_hashes_match=True,source_sha256=hashes,validation=check,recorded_decision_compute_seconds=sum(times),
   max_recorded_decision_compute_seconds=max(times,default=0))
  (d/'audit.validation.json').write_text(json.dumps(check,ensure_ascii=False,indent=2)+'\n');results.append(result)
  print(name,recorded['status'],'validated events',len(rows),'goals',check['goals_satisfied'])
 report=dict(run=str(run),settings=batch['settings'],counts=dict(Counter(x['recorded_status'] for x in results)),
  total_recorded_events=sum(x['events'] for x in results),runs=results,
  scope='Recorded prefixes only. Timeout status does not identify the interrupted protocol stage or unrecorded final physical state.')
 (out/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':main()
