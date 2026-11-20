"""Python-only planning and execution of ATS tasks with explicit automata."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from .model import load_problem, finite
from .simulation import run, validate_events

PROJECT=Path(__file__).resolve().parents[1]
DATA=PROJECT.parent.parent/"data"
DEFAULT="baselines/pdts_ipdts/nominal.json"


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument("--instance",help="JSON path inside code/data; default "+DEFAULT)
    source.add_argument("--scenario",type=Path)
    parser.add_argument("--search-time",type=float,default=1.0)
    parser.add_argument("--max-nodes",type=int,default=10000)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--check-input",action="store_true")
    args=parser.parse_args(argv)
    try:
        finite(args.search_time,"search_time",True)
        if args.max_nodes<1:
            raise ValueError("max_nodes must be positive")
        path=args.scenario.resolve() if args.scenario else (DATA/(args.instance or DEFAULT)).resolve()
        if not args.scenario and not path.is_relative_to(DATA.resolve()):
            raise ValueError("--instance must stay inside code/data")
        content=path.read_bytes()
        data=json.loads(content)
        problem=load_problem(data)
        validate_events(data,problem)
        started=time.perf_counter()
        result={"status":"input_validated","success":None} if args.check_input else run(problem,data,args.search_time,args.max_nodes)
        result.update(algorithm="PDTS_IPDTS_python",scenario=data.get("name",path.stem),input=str(path),
                      input_sha256=hashlib.sha256(content).hexdigest(),wall_seconds=time.perf_counter()-started,
                      implementation="Paper-based Python reconstruction; no upstream source available",
                      execution_model="ATS_automata_straight_line",common_pddl_adapter=False)
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
        print(json.dumps({k:result[k] for k in ["algorithm","scenario","status","success"]}))
        if "plan" in result and result["plan"].get("suffix"):
            for label in ["prefix","transition","suffix"]:
                print(label+": "+" -> ".join(s["task"] for s in result["plan"][label]))
        if args.output:
            print("Result:",args.output)
        return 0 if result["success"] is not False else 1
    except (OSError,ValueError,KeyError,TypeError) as error:
        parser.error(str(error))
