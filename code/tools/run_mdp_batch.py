"""Run one MDP seed per physical core, synchronizing between conditions."""

import argparse
from collections import Counter, defaultdict
from contextlib import suppress
from functools import partial
import json
import os
from pathlib import Path
import signal
from statistics import mean
import subprocess
import sys
import tempfile

from report_mdp_search_volume import write_report

SELECTION_NAMES = {
    "rootInterval": "Root-interval",
    "avg": "Earliest",
    "rootIntervalConditional": "Root-interval (conditional mean)",
}


def physical_cpu_ids():
    cpu_by_core = {}
    for cpu in sorted(os.sched_getaffinity(0)):
        topology = Path(f"/sys/devices/system/cpu/cpu{cpu}/topology")
        siblings = (topology / "thread_siblings_list").read_text().strip()
        cpu_by_core.setdefault(siblings, cpu)
    return list(cpu_by_core.values())


def stop_workers(workers):
    active = [process for _, process, _ in workers if process.poll() is None]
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


def run_heuristic(command, batch_dir, heuristic, cpu_by_seed):
    print(f"[MDP] {heuristic} · seed {len(cpu_by_seed)}개 동시 실행", flush=True)
    environment = dict(os.environ, PYTHONHASHSEED="0")
    workers = []
    try:
        for seed, cpu in cpu_by_seed.items():
            output = batch_dir / f"seed{seed}" / heuristic
            output.mkdir(parents=True)
            log = output / "run.log"
            with log.open("wb") as stream:
                process = subprocess.Popen(
                    [*command, "--seed", str(seed), "--heuristic", heuristic, "--output", str(output)],
                    stdin=subprocess.DEVNULL, stdout=stream, stderr=subprocess.STDOUT,
                    env=environment, start_new_session=True,
                    preexec_fn=partial(os.sched_setaffinity, 0, {cpu}),
                )
                workers.append((seed, process, log))
            print(f"  seed {seed} · CPU {cpu} · {log}", flush=True)

        success = True
        for seed, process, log in workers:
            status = process.wait()
            # The runner returns 2 for benchmark outcomes other than solved.
            if status not in (0, 2) or not log.with_name("summary.json").is_file():
                print(f"  seed {seed} 실행 오류 ({status}) · {log}", flush=True)
                success = False
        return success
    finally:
        stop_workers(workers)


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
                                     usage="%(prog)s [all|HEURISTIC ...] [--seeds 1-10|random|N ...] [--selections NAME ...] [worker options]",
                                     description="각 seed를 별도 코어에서 실행합니다. --benchmarks, --instances, --steps 등은 각 MDP 실행에 적용합니다.")
    parser.add_argument("--output-prefix", type=Path, required=True)
    parser.add_argument("--seeds", "--seed", nargs="+", required=True)
    parser.add_argument("--heuristics", "--heuristic", nargs="+", required=True)
    parser.add_argument("--selections", nargs="+", choices=SELECTION_NAMES)
    parser.add_argument("--heuristic-catalog", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--dry-run", action="store_true", help="확장한 seed와 휴리스틱을 확인합니다.")
    arguments = sys.argv[1:]
    if "--" in arguments:
        split = arguments.index("--")
        args, worker_options = parser.parse_known_args(arguments[:split])
        command = [*arguments[split + 1:], *worker_options]
    else:
        parser.add_argument("command", nargs=argparse.REMAINDER)
        args = parser.parse_args(arguments)
        command = args.command
    if not command:
        parser.error("MDP 실행 명령이 필요합니다.")
    if args.heuristic_catalog:
        catalog = subprocess.run(
            [sys.executable, "-B", str(args.heuristic_catalog), "mdp", "--resolve-selection",
             "--heuristics", *args.heuristics, "--seeds", *args.seeds],
            stdout=subprocess.PIPE, text=True,
        )
        if catalog.returncode:
            return catalog.returncode
        selection = json.loads(catalog.stdout)
        args.heuristics, args.seeds = selection["heuristics"], selection["seeds"]
    else:
        try:
            args.seeds = [int(s) for s in args.seeds]
        except ValueError:
            parser.error("seed 범위와 random을 사용하려면 ./run/run_mdp.sh batch로 실행하세요.")
    if len(set(args.seeds)) != len(args.seeds):
        parser.error("SEEDS에 중복된 값이 있습니다.")
    if len(set(args.heuristics)) != len(args.heuristics):
        parser.error("HEURISTICS에 중복된 값이 있습니다.")
    if args.selections and len(set(args.selections)) != len(args.selections):
        parser.error("SELECTIONS에 중복된 값이 있습니다.")
    print("휴리스틱:", ", ".join(args.heuristics))
    print("seed:", ", ".join(map(str, args.seeds)), flush=True)
    if args.dry_run:
        return 0
    try:
        cpus = physical_cpu_ids()
    except OSError as error:
        parser.error(f"CPU의 물리 코어 구성을 확인할 수 없습니다. {error}")
    if len(cpus) < len(args.seeds):
        parser.error(f"배정 가능한 물리 코어가 {len(cpus)}개이고 seed는 {len(args.seeds)}개입니다.")
    cpu_by_seed = dict(zip(args.seeds, cpus))
    args.output_prefix.parent.mkdir(parents=True, exist_ok=True)
    batch_dir = Path(tempfile.mkdtemp(prefix=args.output_prefix.name, dir=args.output_prefix.parent))
    (batch_dir / "seed_cpu_map.json").write_text(json.dumps(cpu_by_seed, indent=2) + "\n")
    print(f"결과 폴더 {batch_dir}", flush=True)

    for selection in args.selections or [None]:
        output = batch_dir / selection if selection else batch_dir
        selection_command = [*command, "--selection-type", selection] if selection else command
        if selection:
            output.mkdir()
            print(f"[MDP] {SELECTION_NAMES[selection]} · {output}", flush=True)
        for heuristic in args.heuristics:
            success = run_heuristic(selection_command, output, heuristic, cpu_by_seed)
            write_report(output)
            if args.selections:
                write_selection_report(batch_dir, args.selections)
            print(f"[MDP] {heuristic} 완료 · 집계 {output / 'search_volume.md'}", flush=True)
            if not success:
                return 1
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
