"""Diagnostic oracle for a recorded YAML/native run; never used by the planner.

Run from the project root. AUDIT_PREFIXES chooses recorded event counts;
AUDIT_ACTIONS limits leaf probes; AUDIT_DECIDE_ITERS runs fixed-iteration MCTS.
The output argument is a JSON report. The preserved Python engine source is
unchanged. Unique immutable action objects use their IDs for equality/hash;
this changes representation cost, not candidate order or action semantics.
Repeated probability values retain separate outcome rows for NumPy sampling.
Calendar installation and recorded physical states are explicit audit inputs.
This compares the compiled snap model; source-YAML replay is a separate check.
"""
import sys,json,random,time,os
from pathlib import Path
from fractions import Fraction
import numpy as np
import signal,traceback
def alarm(sig,frame):
 traceback.print_stack(frame);raise TimeoutError("Python audit time limit")
signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tp_mcts_cpp.model_compiler import load_model_compiler
up,_=load_model_compiler();s=up.shortcuts
from tp_mcts_cpp.vendor_model.engines.mdp import MDP
from tp_mcts_cpp.vendor_model.engines.solvers.mcts import C_MCTS
from tp_mcts_cpp.vendor_model.engines.utils import create_init_stn,update_stn
from tp_mcts_cpp.vendor_model.model.effect import ProbabilisticEffect

def parse(path):
 lines=iter(Path(path).read_text().splitlines());h=next(lines).split();count=int(h[2]);initials=list(map(int,h[7:7+int(h[6])]))
 def bits():
  row=list(map(int,next(lines).split()));assert row[0]==len(row)-1;return set(row[1:])
 data=dict(count=int(h[1]),deadline=float(h[3]),discount=float(h[4]),initial_starts=initials,keys=bits(),initial=bits(),goals=bits(),actions=[])
 for i in range(count):
  x=next(lines).split();a=dict(kind=int(x[0]),pair=int(x[1]),duration=Fraction(x[4]),execution=int(x[3]),automatic=int(x[6]),same_time=int(x[7]))
  for key in ('pos','neg','add','del','relevant'):a[key]=bits()
  a['groups']=[]
  for g in range(int(next(lines))):
   group=dict(affected=bits(),cases=[])
   for c in range(int(next(lines))):
    case=dict(pos=bits(),neg=bits(),outcomes=[])
    for o in range(int(next(lines))):case['outcomes'].append(dict(p=float(next(lines)),add=bits(),delete=bits()))
    group['cases'].append(case)
   a['groups'].append(group)
  data['actions'].append(a)
 return data

class Outcomes:
 def __init__(self,rows):self.rows=rows
 def __len__(self):return len(self.rows)
 def keys(self):return [p for p,e in self.rows]
 def values(self):return [e for p,e in self.rows]

class IndexedInstant(up.engines.InstantaneousAction):
 __hash__=object.__hash__
 def __eq__(self,other):return self is other
class IndexedStart(up.engines.InstantaneousStartAction):
 __hash__=object.__hash__
 def __eq__(self,other):return self is other
class IndexedEnd(up.engines.InstantaneousEndAction):
 __hash__=object.__hash__
 def __eq__(self,other):return self is other

def convert(data):
 p=up.model.Problem('audit');typ=s.UserType('AuditAction');executing=up.model.Fluent('inExecution',s.BoolType(),a=typ);p.add_fluent(executing,default_initial_value=False)
 execution={a['execution']:i for i,a in enumerate(data['actions']) if a['kind']==1}
 auxiliary=set().union(*(a['add']-a['relevant'] for a in data['actions'] if a['kind']==1))
 facts=[]
 for i in range(data['count']):
  if i in execution or i in auxiliary:
   obj=up.model.Object('start-op'+str(execution[i]) if i in execution else 'aux'+str(i),typ);p.add_object(obj);f=executing(obj)
  else:
   fluent=up.model.Fluent('f'+str(i),s.BoolType());p.add_fluent(fluent,default_initial_value=False);f=fluent()
  facts.append(f);p.set_initial_value(f,i in data['initial'])
 actions=[]
 for i,a in enumerate(data['actions']):
  name='op'+str(i if a['kind']!=2 else a['pair'])
  cls={0:IndexedInstant,1:IndexedStart,2:IndexedEnd}[a['kind']]
  obj=cls(('start_' if a['kind']==1 else 'end_' if a['kind']==2 else '')+name)
  if a['kind']==1:
   assert a['duration'].denominator==1
   obj._set_fixed_duration(up.model.timing.FixedDuration(s.Int(int(a['duration']))))
  for src,dst in [('pos','_pos_preconditions'),('neg','_neg_preconditions'),('add','_add_effects'),('del','_del_effects')]:setattr(obj,dst,{facts[f] for f in a[src]})
  for group in a['groups']:
   def fn(state,params,group=group):
    for case in group['cases']:
     if {facts[f] for f in case['pos']}<=state.predicates and not {facts[f] for f in case['neg']}&state.predicates:
      return Outcomes([(o['p'],{**{facts[f]:True for f in o['add']},**{facts[f]:False for f in o['delete']}}) for o in case['outcomes']])
    raise AssertionError('No probability case')
   obj._probabilistic_effects.append(ProbabilisticEffect([facts[f] for f in group['affected']],fn))
  actions.append(obj)
 for i,a in enumerate(data['actions']):
  if a['kind']==1:actions[i]._set_end_action(actions[a['pair']])
  if a['kind']==2:actions[i]._set_start_action(actions[a['pair']])
 p._actions=actions
 for f in data['goals']:p.add_goal(facts[f])
 p.set_deadline(s.Timing(delay=int(data['deadline']),timepoint=s.Timepoint(s.TimepointKind.START)))
 return p,facts,actions

if __name__=='__main__':
 base=Path(sys.argv[1]);data=parse(base/'input.native');problem,facts,actions=convert(data);mdp=MDP(problem,data['discount']);stn=create_init_stn(mdp)
 for i in data['initial_starts']:
  n=update_stn(stn,actions[i],None);stn.fix_action_time(n,0)
 previous=up.plans.stn.STNPlanNode(up.model.timing.TimepointKind.GLOBAL_START)
 rows=[json.loads(x) for x in (base/'trace.jsonl').read_text().splitlines()]
 stops=set(map(int,os.environ.get('AUDIT_PREFIXES','0').split(',')));output=[]
 for prefix in range(len(rows)+1):
  if prefix:
   row=rows[prefix-1];previous=update_stn(stn,actions[row['action_id']],previous);stn.fix_action_time(previous,float(row['time']));assert stn.is_consistent()
   ids=set(row['state'])
  else:
   ids=set(data['initial'])
   for i in data['initial_starts']:
    ids.update(data['actions'][i]['add']);ids.difference_update(data['actions'][i]['del'])
  if prefix not in stops:continue
  state=up.engines.State({facts[f] for f in ids});solver=C_MCTS(mdp,None,state,40,10,stn,'rootInterval',10,previous)
  rec=dict(prefix=prefix,candidate_ids_all=[actions.index(a) for a in solver.root_node.children],mdp_legal=[actions.index(a) for a in mdp.legal_actions(state)],candidates=[])
  if os.environ.get('AUDIT_DECIDE_ITERS'):
   np.random.seed(0);random.seed(0);iterations=int(os.environ['AUDIT_DECIDE_ITERS'])
   for _ in range(iterations):solver.selection_root_interval(solver.root_node)
   chosen=solver.best_action(solver.root_node)
   rec=dict(prefix=prefix,action=-1 if chosen==-1 else actions.index(chosen),iterations=iterations,root_visits=int(solver.root_node.count),actions=[dict(id=actions.index(a),visits=int(n.count),value=n.value if n.count else None) for a,n in solver.root_node.children.items()])
   output.append(rec);print(json.dumps(rec),flush=True);continue
  for a,node in solver.root_node.children.items():
   if os.environ.get('AUDIT_ACTIONS') and actions.index(a) not in set(map(int,os.environ['AUDIT_ACTIONS'].split(','))):continue
   np.random.seed(0);random.seed(0)
   _,next_state,_=mdp.step(state,a);child,_=solver.create_Snode_root_interval(next_state,1,node.stn,node)
   value=solver.heuristic(child);lower,upper=node.stn.get_legal_interval(node.STNNode)
   rec['candidates'].append(dict(id=actions.index(a),value=value,lower=lower,upper=upper))
  output.append(rec);print(json.dumps(rec),flush=True)
 Path(sys.argv[2]).write_text(json.dumps(output,indent=2)+'\n')
