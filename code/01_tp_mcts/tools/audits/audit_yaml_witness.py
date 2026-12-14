"""Construct positive-probability feasibility witnesses for Tomato/Butler p1.

Diagnostic only: choose supported successful outcomes and replay all source
conditions/effects/deadlines. Never used as a rollout or planner input. Original
benchmark files and distributions are unchanged; this is not a planner result.
"""
from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from python.model_input.yaml_compiler import YamlInput
from python.validation.yaml_validation import Replay
from fractions import Fraction

class Witness:
 def __init__(self,folder):
  d=Path('benchmark/02_mdp')/folder;self.sources=[d/'domain.yaml',d/'instance/p1.yaml'];self.model=YamlInput(*self.sources);self.replay=Replay(self.model);self.rows=[]
 def emit(self,meta,t,f,n):
  ids=[self.model.ids[x] for x in f]
  ids += [self.model.number_facts[k][int(v)] for k,v in n.items() if k in self.model.number_facts]
  row=dict(time=float(t),action=meta,state=ids,terminal=False)
  self.replay.step(row);self.rows.append(row)
 def start(self,index):
  a=self.model.data['grounded'][index];f,n=set(self.replay.facts),dict(self.replay.numbers)
  self.replay.apply(a['effects']['at_start'],f,n)
  stage='start'
  if a['transition_at_start']:
   stage='instant';o=next(o for o in a['outcomes'] if o['probability']>0)
   self.replay.apply(o['effects'],f,n)
   if o['finish_at_start']:self.replay.apply(a['effects']['at_end']+o['completion_effects'],f,n)
  self.emit(dict(kind='automatic' if a['automatic'] else 'physical',source=index,action=a['name'],stage=stage),self.replay.now,f,n)
 def normalize(self):
  while True:
   enabled=[i for i,a in enumerate(self.model.data['grounded']) if a['automatic'] and i not in self.replay.pending and all(self.replay.holds(c) for c in a['conditions']['at_start'])]
   if not enabled:break
   self.start(enabled[0])
 def advance(self,t):
  t=Fraction(str(t));self.normalize()
  while True:
   r=self.replay;times=[p['end'] for p in r.pending.values()]+list(r.calendar)+[x[0] for x in r.scheduled]
   if not times or min(times)>t:break
   at=min(times)
   due=[i for i,p in r.pending.items() if p['end']==at]
   if due:
    i=due[0];a=self.model.data['grounded'][i];o=next(o for o in a['outcomes'] if o['probability']>0);assert not o['restore_start']
    f,n=set(r.facts),dict(r.numbers);r.apply(a['effects']['at_end']+(o['completion_effects'] if a['transition_at_start'] else o['effects']),f,n)
    self.emit(dict(kind='automatic' if a['automatic'] else 'physical',source=i,action=a['name'],stage='end',chosen_outcome_probability=float(o['probability'])),at,f,n)
   elif at in r.calendar:
    f,n=set(r.facts),dict(r.numbers);r.apply(r.calendar[at],f,n);self.emit(dict(kind='calendar',stage='end'),at,f,n)
   else:
    effects=next(e for x,e in r.scheduled if x==at);f,n=set(r.facts),dict(r.numbers);r.apply(effects,f,n)
    self.emit(dict(kind='cooldown',stage='end',effects=effects,delay=1800),at,f,n)
   self.normalize()
  self.replay.now=t
 def perform(self,name):
  self.normalize();i=next(i for i,a in enumerate(self.model.data['grounded']) if a['name']==name)
  self.start(i);self.advance(self.replay.now+self.model.data['grounded'][i]['duration'])
 def finish(self,name):
  self.normalize();i=next(i for i,a in enumerate(self.model.data['grounded']) if a['name']==name)
  self.advance(self.replay.pending[i]['end'])
 def save(self,name,output=None):
  assert not self.replay.pending
  missing=[g for g in self.model.data['goals'] if not self.replay.holds(g)];assert not missing,missing
  out=Path(output) if output is not None else Path('results/mdp_audit/20261124_two_p1');out.mkdir(parents=True,exist_ok=True);(out/(name+'_nominal_witness.jsonl')).write_text(''.join(json.dumps(row)+'\n' for row in self.rows))
  (out/(name+'_nominal_symbols.json')).write_text(json.dumps(self.model.symbols(),indent=2)+'\n')
  report=dict(self.replay.report(),kind='positive_probability_source_YAML_feasibility_witness_not_a_planner_solution',pending_physical_actions=0,source_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in self.sources})
  (out/(name+'_nominal_witness.json')).write_text(json.dumps(report,indent=2)+'\n');print(name,report)


def main():
 e=Witness('01_tomato');op=e.perform
 op('open_hive hive1 depot');op('load_basket basket1 depot');op('navigate depot row1');op('press_water_switch stem1 row1')
 for t in ('t01','t02','t03'):op('inspect_ripeness '+t+' row1');op('pick_tomato '+t+' row1');op('place_in_basket '+t+' basket1')
 op('navigate row1 row2');op('press_water_switch stem2 row2')
 for t in ('t04','t05'):op('inspect_ripeness '+t+' row2');op('pick_tomato '+t+' row2');op('place_in_basket '+t+' basket1')
 op('navigate row2 packing');op('unload_basket basket1');op('place_basket basket1 packing')
 for t in ('t01','t02','t03','t04','t05'):op('pack_tomato '+t+' basket1 box1 packing')
 op('send_box_to_conveyor box1 packing');op('navigate packing depot');e.advance(12600);op('close_hive hive1 depot');e.save('tomato')
 e=Witness('02_butler');op=e.perform
 op('prepare_ingredients breakfast kitchen');op('start_cooking breakfast pot1 kitchen');e.finish('cooking_cycle breakfast kitchen');op('turn_off_stove breakfast kitchen');op('plate_meal breakfast pot1 tray_breakfast kitchen')
 def wash():
  op('load_dishwasher pot1 kitchen');op('start_dishwasher pot1 kitchen');e.finish('dishwashing_cycle pot1');op('unload_dishwasher pot1 kitchen');op('store_clean_dishes pot1 kitchen')
 wash()
 op('navigate kitchen bedroom');op('collect_laundry shirt1 laundry1 laundry_basket1 bedroom');op('pick_up laundry_basket1 bedroom');op('navigate bedroom kitchen');op('navigate kitchen laundry_room');op('put_down laundry_basket1 laundry_room');op('load_washer laundry1 laundry_basket1 laundry_room');op('start_washer laundry1 laundry_room');e.finish('washing_cycle laundry1');op('transfer_to_dryer laundry1 laundry_room');op('start_dryer laundry1 laundry_room');e.finish('drying_cycle laundry1');op('unload_dryer laundry1 laundry_basket1 laundry_room');op('fold_laundry shirt1 laundry1 laundry_basket1 laundry_room');op('pick_up laundry_basket1 laundry_room');op('navigate laundry_room kitchen');op('navigate kitchen bedroom');op('put_down laundry_basket1 bedroom');op('store_laundry shirt1 laundry1 laundry_basket1 wardrobe1 bedroom');op('navigate bedroom kitchen')
 op('pick_up shopping_bag1 kitchen');op('navigate kitchen entrance');op('navigate entrance shop');op('put_down shopping_bag1 shop');op('collect_groceries groceries1 shopping_bag1 shop');op('pay_for_groceries groceries1 shop');op('pick_up shopping_bag1 shop');op('navigate shop entrance');op('navigate entrance kitchen');op('put_down shopping_bag1 kitchen');op('store_groceries groceries1 shopping_bag1 kitchen')
 e.advance(28800);op('prepare_ingredients dinner kitchen');op('start_cooking dinner pot1 kitchen');e.finish('cooking_cycle dinner kitchen');op('turn_off_stove dinner kitchen');op('plate_meal dinner pot1 tray_dinner kitchen');wash()
 op('tidy_room kitchen');op('pick_up vacuum1 kitchen');op('vacuum_room kitchen vacuum1');op('put_down vacuum1 kitchen');op('pick_up mop1 kitchen');op('mop_floor kitchen mop1');op('put_down mop1 kitchen');e.finish('floor_drying kitchen');e.save('butler')


if __name__ == "__main__":
 main()
