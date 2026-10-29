"""Run MRTA allocation and repair from the existing JSON, without MATLAB."""
import argparse
import hashlib
import json
from pathlib import Path
from mrta_native.runner import DATA, DEFAULT_INSTANCE, number, validate_scenario, verify_upstream
from .api import solve


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--instance',help='JSON path inside code/data; default '+DEFAULT_INSTANCE)
    source.add_argument('--scenario',type=Path)
    parser.add_argument('--seed',type=int,default=0)
    parser.add_argument('--version',type=int,choices=(4,6,9,12),default=9)
    parser.add_argument('--repair-delay',nargs=3,type=float,action='append',default=[],metavar=('SECONDS','ROBOT','SLOT'))
    parser.add_argument('--replan-on-failure',action='store_true')
    parser.add_argument('--timeout',type=float,default=60.)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--check-input',action='store_true')
    args = parser.parse_args(argv)
    try:
        number(args.timeout,'timeout',1e-12)
        path = args.scenario.expanduser().resolve() if args.scenario else (DATA/(args.instance or DEFAULT_INSTANCE)).resolve()
        if not args.scenario and not path.is_relative_to(DATA.resolve()):
            raise ValueError('--instance must stay inside code/data')
        content = path.read_bytes()
        data = validate_scenario(json.loads(content))
        manifest = verify_upstream()
        for seconds,robot,slot in args.repair_delay:
            number(seconds,'delay')
            number(robot,'robot',1,True)
            number(slot,'slot',1,True)
            if robot > len(data['agents']):
                raise ValueError('Delayed robot is outside the scenario')
        if len(args.repair_delay) > 1:
            raise ValueError('Only one delay per run is supported, matching the source experiment protocol')
        result = (dict(algorithm='MRTA-Python-v'+str(args.version),status='input_validated',success=None,
                       upstream_files_verified=len(manifest['files']),runtime='Python standard library')
                  if args.check_input else solve(data,args.version,args.seed,args.timeout,args.repair_delay,args.replan_on_failure))
        result.update(scenario=data.get('name',path.stem),seed=args.seed,input=str(path),
                      input_sha256=hashlib.sha256(content).hexdigest(),common_pddl_adapter=False)
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
        print(json.dumps({k:result[k] for k in ('algorithm','scenario','status','success','runtime')},ensure_ascii=False))
        if args.output:
            print('Result:',args.output)
        if result['status'] == 'timeout':
            return 2
        return 1 if result['success'] is False else 0
    except (ValueError,OSError,KeyError,TypeError) as error:
        parser.error(str(error))
