"""Run a reference controller using only completed observations, never hidden labels."""
import argparse
from copy import deepcopy
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import random
import sys

FOLDER = Path(__file__).resolve().parent
CODE = next(p for p in FOLDER.parents if (p / 'baseline_common').is_dir())
sys.path.insert(0,str(CODE))
from baseline_common.inputs import load
from baseline_common.sensing import ObservationRequired, SensingWorld, load_environment
from baseline_runtime.model import Decision


def require(condition, message):
    if not condition:
        raise ValueError(message)


def choose(model, state, order):
    """Uses public facts only: whole-stem detect, then pick/scan/place or discard one fruit."""
    legal = set(model.legal(state))
    for target in order:
        for name in ('discard_'+target,'place_'+target):
            choice = Decision('start',name)
            if choice in legal:
                return choice
    for target in order:
        choice = Decision('start','scan_'+target)
        if choice in legal:
            return choice
    resolved = all('resolved '+t in state.facts for t in order)
    returning = Decision('start','navigate_row_depot')
    if resolved and returning in legal:
        return returning
    detect = Decision('start','detect_stem1')
    if detect in legal:
        return detect
    for target in order:
        choice = Decision('start','pick_'+target)
        if choice in legal:
            return choice
    entering = Decision('start','navigate_depot_row')
    if entering in legal and not resolved:
        return entering
    return Decision('wait')


def run_reference(model, environment, reference):
    world = SensingWorld(model,environment)
    trace = []
    for step in range(100):
        if model.terminal(world.state):
            break
        before = world.state
        choice = choose(model,before,reference['target_order'])
        require(choice in model.legal(before),'Reference controller chose an illegal action')
        transition = world.apply(choice)
        trace.append(dict(step=step,time_before=before.time,time_after=world.state.time,
                          choice=choice.label,holding_before=sorted(f for f in before.facts if f.startswith('holding ')),observations=[asdict(o) for o in transition.observations],
                          running=[r.action for r in world.state.running],
                          facts=sorted(world.state.facts),failure=world.state.failure))
    return world,trace


def wait_until(world, at):
    while world.state.time < at:
        require(not world.public_model.terminal(world.state),'World terminated before requested time')
        world.apply(Decision('wait'))
    require(world.state.time == at,'Unsupported reference timestamp')


def validate(environment_path, reference_path):
    args = argparse.Namespace(instance='benchmarks/fixtures/01_tomato_harvesting',domain=None,problem=None,config=None,scenario=None)
    parsed,files,hashes = load(args)
    model,events,_,_,name = parsed
    environment = load_environment(environment_path,model)
    reference = json.loads(reference_path.read_text())
    targets = reference['target_order']
    checks = []
    def check(condition,message):
        require(condition,message)
        checks.append(message)
    check(not events,'No exogenous events')
    check('robot-idle' in model.initial.facts,'One robot executes the symbolic skills')
    check(not any(f in model.initial.facts for f in ('camera-free','scanner-free','arm-free')),
          'No separate camera, scanner or arm resource assumptions')
    check(not any('truth-' in fact or 'observed-' in fact for fact in model.initial.facts),
          'Planner initial state contains neither hidden truth nor classification results')
    detect_names = [a for a in model.actions if a.startswith('detect_')]
    check(detect_names == ['detect_stem1'],'One detect action covers the entire stem')
    check(set(model.sensing_actions['detect_stem1'].targets) == set(targets),
          'Stem detection covers all three tomatoes')
    check(len(model.sensing_actions) == 4,'One stem detect and three single-fruit scans')
    world = SensingWorld(model,environment)
    check(all(Decision('start','scan_'+t) not in model.legal(world.state) for t in targets),
          'No scan is possible before a tomato has been picked')
    world.apply(Decision('start','navigate_depot_row'))
    wait_until(world,3)
    world.apply(Decision('start','detect_stem1'))
    check(not world.observations,'Starting detect reveals no results')
    wait_until(world,4)
    check(not world.observations,'No ripeness result before stem detect finishes')
    try:
        model.advance(world.state,5,random.Random(0))
    except ObservationRequired:
        checks.append('Public rollout requires an explicit observation branch')
    else:
        raise ValueError('Sensing prediction silently omitted the observations')
    wait_until(world,5)
    check(len(world.observations) == 3,'One completed detect emits three ripeness observations')
    check({o.time for o in world.observations} == {5},'All stem ripeness results arrive simultaneously')
    check({o.target for o in world.observations} == set(targets),'Batch observations identify every member')
    check(all(o.sensor == 'detect' for o in world.observations),'Detect gives no freshness information')
    check(not any(f.startswith(('observed-fresh ','observed-rotten ')) for f in world.state.facts),
          'Quality is still unknown after detecting the whole stem')
    ripe = [t for t in targets if 'observed-ripe '+t in world.state.facts]
    require(ripe,'Probe fixture must contain at least one ripe tomato')
    target = ripe[0]
    check(Decision('start','pick_'+target) in model.legal(world.state),
          'Ripe tomato may be picked before its freshness is known')
    check(Decision('start','scan_'+target) not in model.legal(world.state),
          'Detecting a tomato does not make it scannable')
    world.apply(Decision('start','pick_'+target))
    check(Decision('start','scan_'+target) not in model.legal(world.state),
          'Scan must wait for pick completion, not merely pick start')
    wait_until(world,7)
    check('holding '+target in world.state.facts,'Pick completion establishes the held tomato')
    check(Decision('start','navigate_row_depot') not in model.legal(world.state),
          'BRL navigation requires an empty hand even when no skill is running')
    check(Decision('start','scan_'+target) in model.legal(world.state),'Held tomato may now be scanned')
    check(all(Decision('start','scan_'+other) not in model.legal(world.state) for other in targets if other != target),
          'Only the one held tomato can be scanned')
    world.apply(Decision('start','scan_'+target))
    check(Decision('start','navigate_row_depot') not in model.legal(world.state),'Robot remains stationary while scanning')
    check(all(Decision('start',a) not in model.legal(world.state) for a in ('place_'+target,'discard_'+target)),
          'Both place and discard wait for scan completion')
    wait_until(world,9)
    check(len(world.observations) == 3,'No scan observation arrives before its end')
    wait_until(world,10)
    check(len(world.observations) == 4 and world.observations[-1].target == target and world.observations[-1].sensor == 'scan',
          'Scan emits exactly one quality result for the held tomato')
    original_fresh = [t for t,labels in environment['tomatoes'].items() if labels == dict(detect='ripe',scan='fresh')]
    require(len(original_fresh) == 1,'Reference fixtures require exactly one ripe/fresh tomato')
    original_fresh = original_fresh[0]
    runs = []
    for fresh in targets:
        alternate = deepcopy(environment)
        if fresh != original_fresh:
            alternate['tomatoes'][original_fresh],alternate['tomatoes'][fresh] = alternate['tomatoes'][fresh],alternate['tomatoes'][original_fresh]
        actual,trace = run_reference(model,alternate,reference)
        check(model.success(actual.state),'Reference succeeds with fresh target '+fresh)
        check(actual.state.time == reference['single_fresh_fixture_makespans'][fresh],
              'Expected completion time with fresh target '+fresh)
        loaded = [t for t in targets if 'loaded '+t in actual.state.facts]
        discarded = [t for t in targets if 'discarded '+t in actual.state.facts]
        check(loaded == [fresh],'Fresh tomato is loaded onto the robot: '+fresh)
        expected_rotten = [t for t in targets if alternate['tomatoes'][t] == dict(detect='ripe',scan='rotten')]
        check(discarded == expected_rotten,'Picked rotten tomatoes are discarded into onboard trash: '+fresh)
        check(sum(t['choice'].startswith('start:discard_') for t in trace) == len(expected_rotten),
              'Rotten fruit uses the dedicated discard action: '+fresh)
        unripe = [t for t in targets if alternate['tomatoes'][t]['detect'] == 'unripe']
        check(all('on-vine '+t in actual.state.facts for t in unripe),'Unripe tomatoes remain on the stem: '+fresh)
        check(all('scanned '+t not in actual.state.facts for t in unripe),'Unpicked unripe tomatoes are not scanned: '+fresh)
        check(len(actual.observations) == 5,'Three ripeness observations and two held-fruit scans: '+fresh)
        check(sum(t['choice']=='start:detect_stem1' for t in trace) == 1,'Only one detect invocation: '+fresh)
        check(all(len(t['running']) <= 1 for t in trace),'One symbolic skill runs at a time: '+fresh)
        check(all(not t['holding_before'] for t in trace if t['choice'].startswith('start:navigate_')),
              'Robot navigates only with an empty hand: '+fresh)
        for item in trace:
            if item['choice'].startswith('start:scan_'):
                t = item['choice'].removeprefix('start:scan_')
                require(item['holding_before'] == ['holding '+t],'Scan was applied to an unheld or multiple target')
            if item['choice'].startswith('start:pick_'):
                t = item['choice'].removeprefix('start:pick_')
                require('observed-ripe '+t in item['facts'],'Pick occurred before ripe observation')
            if item['choice'].startswith('start:discard_'):
                t = item['choice'].removeprefix('start:discard_')
                require(item['holding_before'] == ['holding '+t] and 'observed-rotten '+t in item['facts'],
                        'Discard requires the held tomato to have a rotten observation')
        runs.append(dict(fresh=fresh,makespan=actual.state.time,loaded=loaded,discarded=discarded,
                         observations=[asdict(o) for o in actual.observations],trace=trace))
    prefix = [[(t['time_before'],t['choice']) for t in r['trace'] if t['time_before'] < 5] for r in runs]
    check(prefix[0] == prefix[1] == prefix[2],'Before bulk detect finishes, private labels cannot affect the policy')
    check(not any('truth-' in f for r in runs for t in r['trace'] for f in t['facts']),'No private truth predicates leak into the policy state')
    return dict(instance=name,status='validated',events=0,grounded_actions=len(model.actions),
                observation_model=model.observation_model,duration_model='fixed',sensor_noise=False,
                deadline=model.deadline,detect_scope='whole stem',scan_scope='one held tomato after pick completion',
                harvest_storage=reference['harvest_storage'],robot_execution=reference['robot_execution'],
                trash_bin_location=reference['trash_bin_location'],discard_duration=reference['discard_duration'],
                default_fixture_fresh=original_fresh,
                default_fixture_makespan=next(r['makespan'] for r in runs if r['fresh']==original_fresh),
                environment_sha256=hashlib.sha256(environment_path.read_bytes()).hexdigest(),
                environment_private=True,input_sha256=hashes,
                reference_sha256=hashlib.sha256(reference_path.read_bytes()).hexdigest(),
                checks=checks,fixtures=runs,clock='End observations precede starts at the same integer timestamp',
                baseline_note='Reference/benchmark verification; existing baseline sensing adapters remain unsupported')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--environment',type=Path,default=FOLDER/'environment.json')
    parser.add_argument('--plan',type=Path,default=FOLDER/'reference_plan.json')
    parser.add_argument('--output',type=Path)
    args = parser.parse_args()
    result = validate(args.environment,args.plan)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('fixtures','checks')},ensure_ascii=False))
    print('Checks passed:',len(result['checks']))
    print('Observed fresh target -> makespan:',[(r['fresh'],r['makespan']) for r in result['fixtures']])


if __name__ == '__main__':
    main()
