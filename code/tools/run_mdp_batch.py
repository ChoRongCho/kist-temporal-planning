"""Schedule independent TP-MCTS runs on disjoint sets of physical cores."""

import argparse
from collections import Counter, defaultdict, deque
from contextlib import suppress
from functools import partial
import fcntl
import json
import os
from pathlib import Path
from random import SystemRandom
import signal
from statistics import mean
import subprocess
import sys
import tempfile
import time

from report_mdp_search_volume import write_report

SELECTION_NAMES = {
    "rootInterval": "Root-interval",
    "avg": "Earliest",
    "rootIntervalConditional": "Root-interval (conditional mean)",
}


def physical_cpu_ids(allowed):
    cpu_by_core = {}
    for cpu in sorted(allowed):
        topology = Path(f"/sys/devices/system/cpu/cpu{cpu}/topology")
        siblings = (topology / "thread_siblings_list").read_text().strip()
        cpu_by_core.setdefault(siblings, cpu)
    return list(cpu_by_core.values())


def cpu_quota(membership=Path("/proc/self/cgroup"), mountinfo=Path("/proc/self/mountinfo")):
    """Whole cores of CPU bandwidth available under visible Linux cgroup limits."""
    groups = {}
    for line in membership.read_text().splitlines():
        _, controllers, group = line.split(":", 2)
        if not controllers:
            groups["cgroup2"] = Path(group)
        elif "cpu" in controllers.split(","):
            groups["cgroup"] = Path(group)

    limits = []
    for line in mountinfo.read_text().splitlines():
        mount, filesystem = line.split(" - ", 1)
        kind, _, options = filesystem.split()[:3]
        if kind not in groups or (kind == "cgroup" and "cpu" not in options.split(",")):
            continue
        mount_root, base = map(Path, mount.split()[3:5])
        group = groups[kind]
        # A container may expose its cgroup as / in its own namespace.
        relative = group.relative_to(mount_root) if group.is_relative_to(mount_root) else group.relative_to("/")
        path = base if ".." in relative.parts else base / relative
        while True:
            if kind == "cgroup2" and (path / "cpu.max").is_file():
                quota, period = (path / "cpu.max").read_text().split()
                if quota != "max":
                    limits.append(int(quota) // int(period))
            elif kind == "cgroup" and (path / "cpu.cfs_quota_us").is_file():
                quota = int((path / "cpu.cfs_quota_us").read_text())
                if quota > 0:
                    limits.append(quota // int((path / "cpu.cfs_period_us").read_text()))
            if path == base:
                break
            path = path.parent
    return max(1, min(limits)) if limits else None


def core_groups(cpu_ids, max_cores, cores_per_run, quota):
    if max_cores < 1 or cores_per_run < 1:
        raise ValueError("전체 코어 수와 실험당 코어 수는 양수여야 합니다.")
    available = min(len(cpu_ids), max_cores)
    if quota is not None:
        available = min(available, quota)
    if available < cores_per_run:
        raise ValueError(f"배정 가능 코어 {available}개, 요청한 실험당 코어 {cores_per_run}개입니다.")
    core_count = available - available % cores_per_run
    selected = SystemRandom().sample(cpu_ids, core_count)
    return [tuple(selected[i:i + cores_per_run]) for i in range(0, core_count, cores_per_run)]


def stop_workers(processes):
    active = [process for process in processes if process.poll() is None]
    for process in active:
        with suppress(ProcessLookupError):
            os.killpg(process.pid, signal.SIGTERM)
    for process in active:
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            with suppress(ProcessLookupError):
                os.killpg(process.pid, signal.SIGKILL)
            process.wait()


def start_run(command, batch_dir, heuristic, job, cpus):
    seed, domain, instance = job
    output = batch_dir / f"seed{seed}" / heuristic
    case_dir = output / domain / instance
    case_dir.parent.mkdir(parents=True, exist_ok=True)
    log = case_dir.parent / f"{instance}.log"
    label = f"seed {seed} · {domain}/{instance} · CPU {','.join(map(str, cpus))}"
    with (output / "run.log").open("a", encoding="utf-8") as index:
        print(f"{label} · {log.relative_to(output)}", file=index)
    print(f"  시작 · {label}", flush=True)
    with log.open("wb") as stream:
        process = subprocess.Popen(
            [*command, "--batch-mode", "worker", "--benchmarks", domain, "--instances", instance,
             "--seed", str(seed), "--heuristic", heuristic, "--output", str(output)],
            stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT,
            env=dict(os.environ, PYTHONHASHSEED="0"), start_new_session=True,
            preexec_fn=partial(os.sched_setaffinity, 0, cpus),
        )
    return process, case_dir


def log_progress(batch_dir, event, heuristic, job, cpus, result=None):
    seed, domain, instance = job
    row = dict(time=time.strftime("%Y-%m-%dT%H:%M:%S%z"), event=event,
               heuristic=heuristic, seed=seed, domain=domain, instance=instance, cpus=cpus)
    if result:
        for key in ("status", "decisions", "events", "search_simulations", "wall_seconds", "reason"):
            if key in result:
                row[key] = result[key]
    with (batch_dir / "progress.jsonl").open("a", encoding="utf-8") as stream:
        print(json.dumps(row, ensure_ascii=False), file=stream)


def run_heuristic(command, batch_dir, settings, inputs, heuristic, groups, resume=False):
    seeds = settings["seeds"]
    pending = deque((seed, domain, instance) for domain, instance in inputs for seed in seeds)
    total = len(pending)
    print(f"[MDP] {heuristic} · {total}건 · 최대 {min(len(groups), total)}건 동시 실행", flush=True)
    active = {}
    assignments = defaultdict(dict)
    results = defaultdict(dict)
    finished = 0
    success = True
    if resume:
        # 완료한 run은 그대로 두고 중단된 run만 같은 seed의 초기 상태부터 다시 시작한다.
        for _ in range(total):
            job = pending.popleft()
            seed, domain, instance = job
            case = batch_dir / f"seed{seed}" / heuristic / domain / instance
            try:
                result = json.loads((case / "result.json").read_text())
            except (OSError, ValueError):
                result = {}
            if result.get("status") and result["status"] != "interrupted":
                results[seed][domain, instance] = result
                assignments[seed][f"{domain}/{instance}"] = result.get("cpu_ids", [])
                finished += 1
                continue
            log = case.with_suffix(".log")
            if case.exists() or log.exists():
                backup = Path(tempfile.mkdtemp(prefix=f"{instance}.partial.", dir=case.parent))
                if case.exists():
                    case.rename(backup / "run")
                if log.exists():
                    log.rename(backup / log.name)
            pending.append(job)
        print(f"  기존 결과 {finished}건 유지 · 남은 실행 {len(pending)}건", flush=True)
    try:
        while pending or active:
            for cpus in groups:
                if cpus in active:
                    process, job, case_dir = active[cpus]
                    status = process.poll()
                    if status is None:
                        continue
                    del active[cpus]
                    finished += 1
                    seed, domain, instance = job
                    # Exit 2 with a result is an ordinary benchmark outcome.
                    try:
                        result = json.loads((case_dir / "result.json").read_text(encoding="utf-8"))
                        label = result["status"]
                        results[seed][domain, instance] = result
                        log_progress(batch_dir, "finish", heuristic, job, cpus, result)
                    except (OSError, ValueError, KeyError) as error:
                        label = f"결과 읽기 실패 ({error})"
                        log_progress(batch_dir, "error", heuristic, job, cpus, {"reason": label})
                        success = False
                    if status not in (0, 2):
                        label += f" · 프로세스 종료 코드 {status}"
                        success = False
                    print(f"  [{finished}/{total}] seed {seed} · {domain}/{instance} · {label}", flush=True)
                if not pending:
                    continue
                job = pending.popleft()
                seed, domain, instance = job
                process, case_dir = start_run(command, batch_dir, heuristic, job, cpus)
                active[cpus] = (process, job, case_dir)
                log_progress(batch_dir, "start", heuristic, job, cpus)
                assignments[seed][f"{domain}/{instance}"] = cpus
            if active:
                time.sleep(.1)
    finally:
        stop_workers(process for process, _, _ in active.values())

    for seed in seeds:
        output = batch_dir / f"seed{seed}" / heuristic
        seed_settings = dict(settings, seed=seed, seeds=[seed], heuristic=heuristic, heuristics=[heuristic], output=str(output))
        runs = [results[seed][domain, instance] for domain, instance in inputs if (domain, instance) in results[seed]]
        summary = dict(settings=seed_settings, runs=runs, cpu_ids_by_problem=assignments[seed])
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return success


def butler_shopping(result_path):
    trace_path = result_path.with_name("trace.jsonl")
    symbols_path = result_path.with_name("symbols.json")
    if not trace_path.is_file() or not symbols_path.is_file():
        return None
    facts = json.loads(symbols_path.read_text(encoding="utf-8"))["facts"]
    shop_open, at_shop = facts.index("(shop-open)"), facts.index("(at shop)")
    paid_facts = {i for i, fact in enumerate(facts) if fact.startswith("(groceries-paid ")}
    reached, paid = False, False
    with trace_path.open(encoding="utf-8") as trace:
        for line in trace:
            state = set(json.loads(line)["state"])
            if shop_open in state:
                reached |= at_shop in state
                paid |= bool(paid_facts & state)
            if reached and paid:
                break
    return reached, paid


def write_selection_report(batch_dir, selections):
    groups = defaultdict(list)
    for selection in selections:
        for path in sorted((batch_dir / selection).glob("seed*/*/*/*/result.json")):
            result = json.loads(path.read_text(encoding="utf-8"))
            key = (result["benchmark"], result["instance"], result["heuristic"], selection)
            groups[key].append((path, result))
    lines = [
        "# TP-MCTS action selection 비교", "",
        "가게 도착과 결제는 `(shop-open)`이 참인 동안 해당 fact가 참이 된 Butler run의 수다.",
        "", "| 문제 | Heuristic | Selection | Success rate | 영업 중 가게 도착 | 영업 중 결제 | Elapsed time per run (s) | 종료 상태 |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for (domain, instance, heuristic, selection), runs in groups.items():
        statuses = Counter(result["status"] for _, result in runs)
        status_text = ", ".join(f"{status} {count}" for status, count in sorted(statuses.items()))
        shop = [butler_shopping(path) for path, _ in runs] if domain == "butler_fo" else []
        observed = [item for item in shop if item is not None]
        reached, paid = (f"{sum(item[i] for item in observed)}/{len(observed)}" if observed else "—" for i in (0, 1))
        seconds = mean(result["wall_seconds"] for _, result in runs)
        lines.append(f"| {domain}/{instance} | {heuristic} | {SELECTION_NAMES[selection]} | {statuses['solved']}/{len(runs)} "
                     f"| {reached} | {paid} | {seconds:.2f} | {status_text} |")
    (batch_dir / "selection_comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run():
    parser = argparse.ArgumentParser(prog="run/run_mdp.sh batch", allow_abbrev=False,
                                     usage="%(prog)s [HEURISTIC ...] [--seeds 1-10] [--max-cores 10] [--cores-per-run 1] [worker options]",
                                     description="같은 휴리스틱에서 도메인·instance·seed 조합을 병렬 실행합니다.",
                                     epilog="--cores-per-run (또는 --cpus), --benchmarks, --instances, --seeds, --steps는 MDP 실행 옵션입니다.")
    parser.add_argument("--output-prefix", type=Path, required=True)
    parser.add_argument("--resume", type=Path, help="중단된 배치 폴더에서 같은 조건으로 이어서 실행")
    parser.add_argument("--max-cores", type=int, default=10, help="배치 시작 시 무작위로 뽑을 물리 코어 수의 상한")
    parser.add_argument("--selections", nargs="+", choices=SELECTION_NAMES)
    parser.add_argument("--dry-run", action="store_true", help="실험 조합, 코어 배정과 최대 동시 실행 수를 출력합니다.")
    arguments = sys.argv[1:]
    split = arguments.index("--") if "--" in arguments else len(arguments)
    args, worker_options = parser.parse_known_args(arguments[:split])
    if not arguments[split + 1:]:
        parser.error("MDP 실행 명령이 필요합니다.")
    command = [*arguments[split + 1:], *worker_options]
    if args.selections and len(set(args.selections)) != len(args.selections):
        parser.error("SELECTIONS에 중복된 값이 있습니다.")
    query = [*command, "--batch-mode", "manifest"]
    if args.dry_run:
        query.append("--dry-run")
    manifest = subprocess.run(query, stdout=subprocess.PIPE, text=True)
    if manifest.returncode:
        return manifest.returncode
    plan = json.loads(manifest.stdout)
    settings, inputs = plan["settings"], plan["inputs"]
    heuristics, seeds = settings["heuristics"], settings["seeds"]
    try:
        allowed = os.sched_getaffinity(0)
        cpus = physical_cpu_ids(allowed)
        quota = cpu_quota()
        groups = core_groups(cpus, args.max_cores, settings["cpus"], quota)
    except (OSError, ValueError) as error:
        parser.error(f"CPU 배정 실패. {error}")
    selections = args.selections or [settings["selection_type"]]
    jobs_per_condition = len(inputs) * len(seeds)
    groups = groups[:jobs_per_condition]
    print(f"휴리스틱 {len(heuristics)}종 × 문제 {len(inputs)}개 × seed {len(seeds)}개 × 선택 방식 {len(selections)}개"
          f" = {len(heuristics) * jobs_per_condition * len(selections)}건")
    print("휴리스틱:", ", ".join(heuristics))
    print("문제:", ", ".join(f"{domain}/{instance}" for domain, instance in inputs))
    print("seed:", ", ".join(map(str, seeds)))
    print(f"사용 가능한 논리 CPU {len(allowed)}개 · 서로 다른 물리 코어 {len(cpus)}개"
          f" · CPU quota 기준 {str(quota) + '코어' if quota is not None else '제한 없음'}")
    print(f"배치 전체 상한 {args.max_cores}코어 · 실험당 {settings['cpus']}코어 · 최대 동시 실행 {len(groups)}건")
    print("이번 실행에서 무작위로 뽑은 CPU ID 묶음:", " ".join(str(list(group)) for group in groups), flush=True)
    if args.dry_run:
        return 0
    os.sched_setaffinity(0, {cpu for group in groups for cpu in group})
    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    batch_dir = args.resume or Path(tempfile.mkdtemp(prefix=args.output_prefix.name, dir=args.output_prefix.parent))
    plan["selections"] = args.selections
    manifest_path = batch_dir / "manifest.json"
    if args.resume:
        if not manifest_path.is_file() or json.loads(manifest_path.read_text()) != plan:
            parser.error("기존 배치의 manifest.json과 실행 설정 또는 입력이 일치하지 않습니다.")
    else:
        manifest_path.write_text(json.dumps(plan, indent=2) + "\n")
    lock = (batch_dir / ".batch.lock").open("a")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        parser.error("해당 배치가 이미 실행 중입니다.")
    allocation = dict(max_cores=args.max_cores, eligible_logical_cpus=len(allowed), eligible_physical_cores=len(cpus), quota_cores=quota,
                      cores_per_run=settings["cpus"], cpu_groups=groups)
    cpu_file = f"cpu_resume_{time.time_ns()}.json" if args.resume else "cpu_allocation.json"
    (batch_dir / cpu_file).write_text(json.dumps(allocation, indent=2) + "\n")
    print(f"결과 폴더 {batch_dir}", flush=True)

    for selection in args.selections or [None]:
        output = batch_dir / selection if selection else batch_dir
        selection_command = [*command, "--selection-type", selection] if selection else command
        if selection:
            output.mkdir(exist_ok=bool(args.resume))
            print(f"[MDP] {SELECTION_NAMES[selection]} · {output}", flush=True)
        condition = dict(settings, selection_type=selection or settings["selection_type"])
        for heuristic in heuristics:
            success = run_heuristic(selection_command, output, condition, inputs, heuristic, groups, resume=bool(args.resume))
            if not success:
                print(f"[MDP] {heuristic} · 실행 오류. 실험별 로그는 {output} 아래에 있습니다.", file=sys.stderr)
                return 1
            write_report(output)
            if args.selections:
                write_selection_report(batch_dir, args.selections)
            print(f"[MDP] {heuristic} 완료 · 집계 {output / 'search_volume.md'}", flush=True)
    print(f"배치 완료 · 결과 폴더 {batch_dir}", flush=True)
    return 0


def terminate(signum, _frame):
    raise SystemExit(128 + signum)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, terminate)
    try:
        raise SystemExit(run())
    except KeyboardInterrupt:
        raise SystemExit(130)
