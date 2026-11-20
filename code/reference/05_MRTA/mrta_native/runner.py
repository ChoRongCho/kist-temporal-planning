import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import uuid

PROJECT = Path(__file__).resolve().parents[1]
CODE = PROJECT.parent.parent
DATA = CODE / "data"
DEFAULT_INSTANCE = "baselines/mrta/repair_delay.json"


def number(value, name, minimum=0, integer=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(name + " must be a finite number")
    if value < minimum or (integer and int(value) != value):
        raise ValueError(name + " is outside its allowed range")
    return value


def validate_scenario(data):
    if not isinstance(data, dict) or data.get("format") != "mrta-native-1":
        raise ValueError("Expected mrta-native-1 JSON; symbolic PDDL/scenario inputs are not MRTA tasks")
    if set(data) - {"format", "name", "agents", "tasks"}:
        raise ValueError("Unsupported MRTA fields; symbolic goals/events/interrupts cannot be silently ignored")
    agents, tasks = data.get("agents"), data.get("tasks")
    if not isinstance(agents, list) or not agents or not isinstance(tasks, list) or len(tasks) < 2:
        raise ValueError("At least one agent and recharge plus one task are required")
    for role, items, position in [("agent", agents, "P0"), ("task", tasks, "wp")]:
        names = []
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"]:
                raise ValueError(role + " needs a nonempty name")
            names.append(item["name"])
            wp = item.get(position)
            if not isinstance(wp, dict) or set(wp) != {"x", "y", "z"}:
                raise ValueError(role + " needs an x/y/z " + position)
            for key in wp:
                number(wp[key], role + "." + position + "." + key, minimum=-math.inf)
        if len(set(names)) != len(names):
            raise ValueError("Duplicate " + role + " names")
    types = set()
    for a in agents:
        if set(a) != {"name", "type", "Ft", "Ft_0", "ts", "P0"}:
            raise ValueError("Agents require exactly name/type/Ft/Ft_0/ts/P0")
        types.add(number(a.get("type"), "type", 1, True))
        number(a.get("Ft"), "Ft", 1e-12)
        number(a.get("Ft_0"), "Ft_0")
        number(a.get("ts"), "ts", 1e-12)
        if a["Ft_0"] > a["Ft"]:
            raise ValueError("Initial battery consumption exceeds capacity")
    if tasks[0]["name"] != "t_R" or sum(t["name"] == "t_R" for t in tasks) != 1:
        raise ValueError("The first task must be the unique recharge task named t_R")
    for index, task in enumerate(tasks):
        if set(task) != {"name", "Hr", "Te", "tmax", "N", "N_hardness", "Relayability", "Fragmentability", "Fl", "wp"}:
            raise ValueError("Unknown or missing native task fields")
        number(task.get("Te"), "Te", 1e-12)
        number(task.get("tmax"), "tmax", 0 if index == 0 else 1e-12)
        number(task.get("N"), "N", 0, True)
        number(task.get("Fl"), "Fl")
        for key in ["N_hardness", "Relayability", "Fragmentability"]:
            number(task.get(key), key, 0, True)
            if task[key] not in (0, 1):
                raise ValueError(key + " must be 0 or 1")
        hr = task.get("Hr")
        if not isinstance(hr, list) or not hr:
            raise ValueError("Hr must contain compatible robot types")
        for h in hr:
            number(h, "Hr", 1, True)
        if len(set(hr)) != len(hr) or not types.intersection(hr):
            raise ValueError("Hr must be distinct and match an available robot")
        if task["Relayability"] and task["Fragmentability"]:
            raise ValueError("A task cannot be both relayable and fragmentable")
        if task["N_hardness"] and task["N"] < 1:
            raise ValueError("Hard coalition sizes must be positive")
        if task["N_hardness"] and task["N"] > sum(a["type"] in hr for a in agents):
            raise ValueError("Not enough compatible robots for a hard coalition")
    return data


def verify_upstream():
    manifest = json.loads((PROJECT / "upstream_manifest.json").read_text())
    for entry in manifest["files"]:
        path = PROJECT / "upstream" / entry["path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError("Upstream file differs from the pinned source: " + entry["path"])
    return manifest


def vector(value):
    if isinstance(value, list):
        return [x for item in value for x in vector(item)]
    return [value]


def structs(value):
    return value if isinstance(value, list) else [value]


def coordination_columns(value):
    if not value:
        return []
    if not isinstance(value[0], list):
        if len(value) != 4:
            raise ValueError("Malformed native coordination vector")
        return [value]
    if len(value) != 4 or len({len(row) for row in value}) != 1:
        raise ValueError("Malformed native coordination matrix")
    return list(zip(*value))


def assess_plan(raw, scenario):
    """Check native schedules, including stricter hard deadlines, independently."""
    agents, tasks = structs(raw["agents"]), structs(raw["tasks"])
    if len(agents) != len(scenario["agents"]) or len(tasks) != len(scenario["tasks"]):
        raise ValueError("Native result changed the number of robots or tasks")
    violations, slots, by_slot, by_task = [], [], {}, {}
    tol = 1e-5
    for ai, (agent, original) in enumerate(zip(agents, scenario["agents"]), 1):
        queue = vector(agent["queue"])
        finishes = vector(agent["tfin_s"])
        if not queue or queue[0] != 0 or len(finishes) < len(queue) or finishes[0] != 0:
            raise ValueError("Malformed native queue or finish times")
        arrays = {k: vector(agent.get(k, [])) for k in ["Td_s", "Tw_s", "Te_s", "delay_s", "ac_Ft_s"]}
        if any(len(arrays[k]) < len(queue)-1 for k in ["Td_s", "Tw_s", "Te_s"]):
            raise ValueError("Native per-slot arrays are incomplete")
        consumed = original["Ft_0"]
        recharge_wp = scenario["tasks"][0]["wp"]
        point = lambda wp: [wp[k] for k in ["x", "y", "z"]]
        safety = max(math.dist(point(recharge_wp), point(wp)) for wp in
                     [original["P0"], *[t["wp"] for t in scenario["tasks"][1:]]])/original["ts"]
        if abs(safety-agent["Ft_saf"]) > tol:
            violations.append(f"robot {ai}: inconsistent safety reserve")
        previous_task = 0
        previous_wp = original["P0"]
        for si, task_id in enumerate(queue[1:], 1):
            if not isinstance(task_id, (int, float)) or int(task_id) != task_id or not 1 <= task_id <= len(tasks):
                raise ValueError("Invalid task index in native queue")
            task_id = int(task_id)
            task = scenario["tasks"][task_id-1]
            travel, wait, duration = (arrays[k][si-1] for k in ["Td_s", "Tw_s", "Te_s"])
            delay = arrays["delay_s"][si-1] if si <= len(arrays["delay_s"]) else 0
            end = finishes[si]
            start = end-duration
            for name, v in [("travel", travel), ("wait", wait), ("duration", duration), ("delay", delay), ("end", end)]:
                number(v, name)
            if abs(end-(finishes[si-1]+travel+wait+duration+delay)) > tol:
                violations.append(f"robot {ai} slot {si}: inconsistent timing")
            if abs(travel-math.dist([previous_wp[k] for k in ["x", "y", "z"]], [task["wp"][k] for k in ["x", "y", "z"]])/original["ts"]) > tol:
                violations.append(f"robot {ai} slot {si}: travel mismatch")
            if original["type"] not in task["Hr"]:
                violations.append(f"robot {ai}: incompatible task {task['name']}")
            consumed = travel+(0 if previous_task == 1 else consumed) if task_id == 1 else travel+wait+duration+delay+(0 if previous_task == 1 else consumed)
            if consumed > original["Ft"]-safety+tol:
                violations.append(f"robot {ai} slot {si}: battery capacity exceeded")
            if task_id != 1 and end > task["tmax"]+tol:
                violations.append(f"task {task['name']}: deadline {task['tmax']} exceeded at {end}")
            slot = {"robot": original["name"], "robot_index": ai, "slot": si, "task": task["name"],
                    "task_index": task_id, "start": start, "end": end, "travel": travel,
                    "waiting": wait, "duration": duration, "delay": delay, "battery_used": consumed}
            slots.append(slot)
            by_slot[ai, si] = slot
            by_task.setdefault(task_id, []).append(slot)
            previous_task, previous_wp = task_id, task["wp"]
    for ti, task in enumerate(scenario["tasks"][1:], 2):
        native = tasks[ti-1]
        nf, na = native["nf"], native["na"]
        number(nf, "nf", 1, True)
        number(na, "na", 1, True)
        assigned = by_task.get(ti, [])
        if task["N_hardness"] and na != task["N"]:
            violations.append(f"task {task['name']}: coalition size mismatch")
        if len(assigned) != nf*na:
            violations.append(f"task {task['name']}: incomplete fragment coverage")
        if not task["Fragmentability"] and not task["Relayability"] and nf != 1:
            violations.append(f"task {task['name']}: invalid fragmentation")
        expected = task["Te"]/nf+(task["Te"]*task["Fl"]/100 if nf > 1 and task["Fragmentability"] else 0)
        if nf == 1 and len(assigned) > 1:
            if any(abs(slot["start"]-assigned[0]["start"]) > tol or abs(slot["end"]-assigned[0]["end"]) > tol for slot in assigned):
                violations.append(f"task {task['name']}: coalition execution is not simultaneous")
        if any(abs(slot["duration"]-expected) > tol for slot in assigned):
            violations.append(f"task {task['name']}: execution duration mismatch")
    for key in ["synchronizations", "relays"]:
        for a, b, c, d in coordination_columns(raw[key]):
            one, two = by_slot.get((a,b)), by_slot.get((c,d))
            if one is None or two is None:
                violations.append(key+": missing slot")
            elif key == "synchronizations" and (abs(one["start"]-two["start"]) > tol or abs(one["end"]-two["end"]) > tol):
                violations.append("Unsynchronized coalition")
            elif key == "relays" and abs(one["end"]-two["start"]) > tol:
                violations.append("Broken relay continuity")
    return {"valid": not violations, "violations": violations, "schedule": slots,
            "makespan": max((slot["end"] for slot in slots), default=0)}


def executable(name):
    found = shutil.which(name)
    if found:
        return found
    if name == "docker":
        candidate = Path("/Applications/Docker.app/Contents/Resources/bin/docker")
        if candidate.is_file():
            return str(candidate)
    raise ValueError(name+" is unavailable; use --docker after building code/reference/05_MRTA/Dockerfile")


def matlab_quote(value):
    return "'"+str(value).replace("'", "''")+"'"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    inputs = p.add_mutually_exclusive_group()
    inputs.add_argument("--instance", help="JSON path inside code/data; default "+DEFAULT_INSTANCE)
    inputs.add_argument("--scenario", type=Path, help="Native mrta-native-1 JSON file")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--version", type=int, choices=[9,12,6,4], default=9, help="Authors' heuristic variants")
    p.add_argument("--repair-delay", nargs=3, type=float, action="append", default=[], metavar=("SECONDS","ROBOT","SLOT"), help="One delay, with 1-based robot/slot indices")
    p.add_argument("--replan-on-failure", action="store_true", help="Call authors' v13 after failed delay repair")
    p.add_argument("--runtime", choices=["matlab","octave"], default="matlab")
    p.add_argument("--docker", action="store_true", help="Run Octave in mrta:local")
    p.add_argument("--timeout", type=float, default=60)
    p.add_argument("--output", type=Path)
    p.add_argument("--check-input", action="store_true", help="Validate input and pinned source without executing")
    args = p.parse_args(argv)
    try:
        number(args.seed,"seed",0,True)
        if args.seed >= 2**32:
            raise ValueError("seed must fit MATLAB's unsigned 32-bit RNG seed")
        number(args.timeout,"timeout",1e-12)
        source = args.scenario.resolve() if args.scenario else (DATA / (args.instance or DEFAULT_INSTANCE)).resolve()
        if not args.scenario and not source.is_relative_to(DATA.resolve()):
            raise ValueError("--instance must stay inside code/data")
        original_bytes = source.read_bytes()
        data = validate_scenario(json.loads(original_bytes))
        manifest = verify_upstream()
        if len(args.repair_delay) > 1:
            raise ValueError("Only one delay per run is supported by this native bridge")
        for seconds, robot, slot in args.repair_delay:
            number(seconds,"delay",0)
            number(robot,"robot",1,True)
            number(slot,"slot",1,True)
            if robot > len(data["agents"]):
                raise ValueError("Delayed robot is outside the scenario")
        output = {"algorithm": "MRTA_native_v"+str(args.version), "scenario": data.get("name",source.stem),
                  "input": str(source), "input_sha256": hashlib.sha256(original_bytes).hexdigest(),
                  "seed": args.seed, "source_repository": manifest["repository"], "source_commit": manifest["commit"],
                  "execution_model": "native_mrta", "common_pddl_adapter": False}
        if args.check_input:
            output.update(status="input_validated", success=None, upstream_files_verified=len(manifest["files"]))
        else:
            engine = executable("docker" if args.docker else args.runtime)
            with tempfile.TemporaryDirectory(prefix="kist-mrta-") as tmp:
                job = Path(tmp)
                (job/"scenario.json").write_bytes(original_bytes)
                job_prefix = Path("/job") if args.docker else job
                project_prefix = Path("/code/reference/05_MRTA") if args.docker else PROJECT
                request={"scenario":str(job_prefix/"scenario.json"),"output":str(job_prefix/"native.json"),
                         "upstream":str(project_prefix/"upstream"),"version":args.version,"seed":args.seed,
                         "delays":args.repair_delay,"replan_on_failure":args.replan_on_failure}
                (job/"request.json").write_text(json.dumps(request)+"\n")
                expression="addpath("+matlab_quote(project_prefix/"matlab")+"); mrta_run("+matlab_quote(job_prefix/"request.json")+");"
                if args.docker:
                    container_name="mrta-"+uuid.uuid4().hex
                    command=[engine,"run","--name",container_name,"--rm","--platform","linux/amd64","--network","none","--read-only","--tmpfs","/tmp",
                             "--mount","type=bind,source="+str(CODE)+",target=/code,readonly",
                             "--mount","type=bind,source="+str(job)+",target=/job","mrta:local","--eval",expression]
                else:
                    command=[engine,"-batch",expression] if args.runtime=="matlab" else [engine,"--no-gui","--quiet","--no-init-file","--no-site-file","--eval",expression]
                started=time.perf_counter()
                try:
                    completed=subprocess.run(command,text=True,capture_output=True,timeout=args.timeout,cwd=job)
                except subprocess.TimeoutExpired:
                    if args.docker:
                        subprocess.run([engine,"stop","--time","1",container_name],capture_output=True,timeout=10)
                    output.update(status="timeout",success=False,failure="Native execution exceeded timeout",wall_seconds=time.perf_counter()-started)
                else:
                    output.update(wall_seconds=time.perf_counter()-started,backend_stdout=completed.stdout,backend_stderr=completed.stderr)
                    if completed.returncode or not (job/"native.json").exists():
                        output.update(status="runtime_error",success=False,failure="MATLAB/Octave process failed")
                    else:
                        raw=json.loads((job/"native.json").read_text())
                        output["native"]=raw
                        if raw["status"]=="error":
                            output.update(status="runtime_error",success=False,failure=raw["error"])
                        else:
                            assessed=assess_plan(raw,data)
                            success=assessed["valid"] and raw["status"]=="planned"
                            output.update(assessed)
                            output.update(status="success" if success else "plan_failed",success=success,
                                          failure=None if success else (assessed["violations"] or [raw["status"]]))
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(json.dumps(output,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
        print(json.dumps({k:output[k] for k in ["algorithm","scenario","status","success"]},ensure_ascii=False))
        if args.output:
            print("Result:",args.output)
        if output["status"] in ["runtime_error","timeout"]:
            print(output["failure"])
            print(output.get("backend_stderr", ""))
            return 2
        return 1 if output["success"] is False else 0
    except (ValueError,OSError,KeyError,TypeError) as error:
        p.error(str(error))
