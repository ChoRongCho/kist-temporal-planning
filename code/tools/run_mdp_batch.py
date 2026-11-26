"""Run one MDP seed per physical core, synchronizing between heuristics."""

import argparse
from contextlib import suppress
from functools import partial
import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile

from report_mdp_search_volume import write_report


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
            if status not in (0, 2):
                print(f"  seed {seed} 실행 오류 ({status}) · {log}", flush=True)
                success = False
        return success
    finally:
        stop_workers(workers)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-prefix", type=Path, required=True)
    parser.add_argument("--seeds", type=int, nargs="+", required=True)
    parser.add_argument("--heuristics", nargs="+", required=True)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("MDP 실행 명령이 필요합니다.")
    if len(set(args.seeds)) != len(args.seeds):
        parser.error("SEEDS에 중복된 값이 있습니다.")
    if len(set(args.heuristics)) != len(args.heuristics):
        parser.error("HEURISTICS에 중복된 값이 있습니다.")
    try:
        cpus = physical_cpu_ids()
    except OSError as error:
        parser.error(f"CPU의 물리 코어 구성을 확인할 수 없습니다. {error}")
    if len(cpus) < len(args.seeds):
        parser.error(f"배정 가능한 물리 코어가 {len(cpus)}개이고 seed는 {len(args.seeds)}개입니다.")
    cpu_by_seed = dict(zip(args.seeds, cpus))
    batch_dir = Path(tempfile.mkdtemp(prefix=args.output_prefix.name, dir=args.output_prefix.parent))
    (batch_dir / "seed_cpu_map.json").write_text(json.dumps(cpu_by_seed, indent=2) + "\n")
    print(f"결과 폴더 {batch_dir}", flush=True)

    for heuristic in args.heuristics:
        success = run_heuristic(command, batch_dir, heuristic, cpu_by_seed)
        write_report(batch_dir)
        print(f"[MDP] {heuristic} 완료 · 집계 {batch_dir / 'search_volume.md'}", flush=True)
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
