"""Run baselines on identical source files; separate unsupported inputs from failed plans."""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))
from baseline_common.inputs import NAMES, add_inputs, load, record
from baseline_runtime.paths import DEFAULT_INSTANCE

PROJECTS = {'changmin':'reference/00_changmin', 'tp_mcts':'reference/01_TP_MCTS',
            'hops':'reference/02_HOPS', 'onplan':'reference/03_OnPlan', 'rae_upom':'reference/04_RAE_UPOM',
            'mrta':'reference/05_MRTA', 'pdts_ipdts':'reference/06_PDTS_IPDTS', 'modular_printers':'reference/07_Modular_Printers'}
NATIVE = {'changmin', 'tp_mcts'}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    add_inputs(p)
    p.add_argument('--baselines', nargs='+', choices=PROJECTS, default=list(NAMES))
    p.add_argument('--seeds', nargs='+', type=int, default=[0])
    p.add_argument('--search-time', type=float, default=1.)
    p.add_argument('--iterations', type=int, default=1000)
    p.add_argument('--depth', type=int, default=60)
    p.add_argument('--run-timeout', type=float, default=120.)
    p.add_argument('--output-dir', type=Path, default=CODE.parent/'results'/('baseline_'+str(time.time_ns())))
    p.add_argument('--docker', action='store_true', help='Run in the existing tp-mcts:local image')
    args = p.parse_args(argv)
    if len(set(args.baselines)) != len(args.baselines) or len(set(args.seeds)) != len(args.seeds):
        p.error('Duplicate baseline or seed')
    if (not args.baselines or not args.seeds or min(args.iterations,args.depth) <= 0 or
            not all(math.isfinite(x) and x > 0 for x in (args.search_time,args.run_timeout))):
        p.error('Search limits and timeout must be positive and finite')
    try:
        parsed, inputs, hashes = load(args)
    except (ValueError,OSError,KeyError,TypeError) as error:
        p.error(str(error))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.docker:
        forward=['--baselines',*args.baselines,'--seeds',*[str(x) for x in args.seeds],
                 '--search-time',str(args.search_time),'--iterations',str(args.iterations),
                 '--depth',str(args.depth),'--run-timeout',str(args.run_timeout),'--output-dir','/results']
        if args.check_input:
            forward.append('--check-input')
        for role,path in inputs.items():
            if not path.is_relative_to(CODE):
                p.error('Docker input must be inside code/: '+str(path))
            forward += ['--'+role, str(Path('/code')/path.relative_to(CODE))]
        docker=shutil.which('docker') or '/Applications/Docker.app/Contents/Resources/bin/docker'
        command=[docker,'run','--rm','--network','none','--read-only','--tmpfs','/tmp',
                 '--env','PYTHONDONTWRITEBYTECODE=1',
                 '--mount','type=bind,source='+str(CODE)+',target=/code,readonly',
                 '--mount','type=bind,source='+str(args.output_dir.resolve())+',target=/results',
                 '--workdir','/code','tp-mcts:local','python3','/code/tools/compare_baselines.py',*forward]
        return subprocess.run(command).returncode
    rows=[]
    for name in args.baselines:
        for seed in args.seeds:
            output=(args.output_dir/(name+'_'+str(seed)+'.json')).resolve()
            if output.exists():
                p.error('Refusing to reuse a previous result: '+str(output))
            data=record('tp_mcts' if name=='changmin' else name,parsed,inputs,hashes)
            if name=='changmin':
                data['algorithm']='Changmin'
            data.update(seed=seed, baseline=name)
            if args.check_input or data['support']!='supported':
                pass
            elif name in NATIVE and any(importlib.util.find_spec(x) is None for x in ['numpy','dill','networkx']):
                data.update(status='runtime_unavailable',success=None,
                            failure='TP-MCTS dependencies missing: numpy/dill/networkx; use --docker or requirements')
            else:
                command=[sys.executable,str(CODE/PROJECTS[name]/'main.py'),
                         '--seed',str(seed),'--search-time',str(args.search_time),'--output',str(output)]
                for role,path in inputs.items():
                    command+=['--'+role,str(path)]
                if name in NATIVE:
                    command+=['--solve','--search-depth',str(args.depth),
                              '--log-dir',str((args.output_dir/'native_logs'/name/str(seed)).resolve())]
                else:
                    command+=['--iterations',str(args.iterations),'--depth',str(args.depth)]
                started=time.perf_counter()
                try:
                    completed=subprocess.run(command,text=True,capture_output=True,timeout=args.run_timeout,
                                             env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
                except subprocess.TimeoutExpired:
                    data.update(status='timeout',success=None,failure='Run exceeded --run-timeout')
                else:
                    if output.exists() and completed.returncode in (0,1,2,3):
                        fresh=json.loads(output.read_text())
                        if fresh.get('input_sha256')!=hashes:
                            raise RuntimeError('Input hashes differ for '+name)
                        fresh.setdefault('status','success' if fresh['success'] else 'plan_failed')
                        data.update(fresh)
                        data['baseline']=name
                    else:
                        data.update(status='runtime_error',success=None,failure='Baseline process failed',
                                    returncode=completed.returncode,stderr=completed.stderr[-10000:],
                                    stdout=completed.stdout[-10000:])
                data['wall_seconds']=time.perf_counter()-started
            if {k:hashlib.sha256(path.read_bytes()).hexdigest() for k,path in inputs.items()}!=hashes:
                raise RuntimeError('Input bytes changed during '+name)
            output.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
            keys=['baseline','algorithm','scenario','seed','status','support','reasons','success','failure',
                  'time','decisions','interruptions','search_seconds','wall_seconds','execution_model',
                  'input_sha256','adaptation','implementation']
            row={key:data.get(key) for key in keys}
            rows.append(row)
            print(name,'seed='+str(seed),row['status'],'success='+str(row['success']),
                  'time='+str(row['time']),'search_seconds='+str(row['search_seconds']))
    summary=dict(instance=args.instance or (None if args.scenario or args.domain else DEFAULT_INSTANCE),
                 inputs={k:str(v) for k,v in inputs.items()},input_sha256=hashes,
                 search_time=args.search_time,iterations=args.iterations,depth=args.depth,
                 check_input_only=args.check_input,status_counts=dict(Counter(r['status'] for r in rows)),runs=rows,
                 comparison_note='Unsupported/unimplemented/runtime-unavailable rows are not planning failures. '
                                 'Search wall time is measured separately from simulated mission time; '
                                 'different execution models/adaptations require separate interpretation.')
    (args.output_dir/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print('Same input SHA-256 verified for all',len(rows),'rows.')
    print('Summary:',args.output_dir/'summary.json')
    return 2 if any(r['status'] in ('runtime_error','timeout') for r in rows) else 0

if __name__=='__main__':
    raise SystemExit(main())
