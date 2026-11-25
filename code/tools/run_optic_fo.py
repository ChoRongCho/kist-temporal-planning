#!/usr/bin/env python3
"""OPTIC batch runtime; configure through run/run_offline.sh."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shlex
import signal
import subprocess
import sys
import tempfile
import threading
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from benchmark_catalog import OFFLINE_BENCHMARKS

ALL_DOMAINS = ('all', '01_offline', 'offline')

def select_inputs(root, benchmark, instance_names):
    base = root / 'benchmark/01_offline'
    if benchmark in ALL_DOMAINS:
        folders = sorted(p for p in base.iterdir() if p.is_dir() and (p/'domain.pddl').is_file())
    else:
        if benchmark.startswith(('01_offline/', 'offline/')):
            benchmark = benchmark.split('/', 1)[1]
        aliases = {'01_tomato_fo':'01_tomato', '02_butler_fo':'02_butler',
                   '05_barman_fo':'03_barman', '06_cafe_fo':'04_cafe'}
        aliases.update({str(i): Path(folder).name for i, folder in enumerate(OFFLINE_BENCHMARKS, 1)})
        name = aliases.get(benchmark, benchmark)
        if not re.fullmatch(r'[0-9]{2}_[a-zA-Z0-9_]+', name):
            raise ValueError(f'도메인 또는 01_offline을 지정하세요: {benchmark}')
        folders = [base / name]
    if not folders:
        raise ValueError(f'실행할 offline 도메인이 없습니다: {base}')
    inputs = []
    for folder in folders:
        domain = folder/'domain.pddl'
        if not domain.is_file():
            raise ValueError(f'domain 파일이 없습니다: {domain}')
        if instance_names == ['all']:
            problems = sorted((folder/'instance').glob('*.pddl'), key=lambda p: [
                (0, int(s)) if s.isdigit() else (1, s) for s in re.split(r'(\d+)', p.name)])
        else:
            problems = [folder/'instance'/(n if n.endswith('.pddl') else n+'.pddl') for n in instance_names]
        if not problems or any(not p.is_file() for p in problems):
            raise ValueError(f'{folder.name} 인스턴스 경로를 확인하세요: {[str(p) for p in problems]}')
        if len(set(problems)) != len(problems):
            raise ValueError('INSTANCES에 중복된 인스턴스가 있습니다.')
        inputs.extend((folder.name, domain, problem) for problem in problems)
    return inputs


def main():
    argv = sys.argv[1:]
    if argv and not argv[0].startswith('-'):
        # Previously the shell passed a single domain and a counted instance list.
        root, benchmark, planner, cores, memory, seconds, results, count, *rest = argv
        count = int(count)
        argv = ['--root', root, '--benchmarks', benchmark, '--planner', planner,
                '--cpus', cores, '--memory-gib', memory, '--time-limit', seconds,
                '--results-dir', results, '--instances', *rest[:count],
                *(f'--planner-option={opt}' for opt in rest[count:])]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument('--benchmarks', required=True, nargs='+')
    parser.add_argument('--instances', required=True, nargs='+')
    parser.add_argument('--planner', required=True)
    parser.add_argument('--planner-option', action='append', default=[])
    parser.add_argument('--cpus', required=True, type=int)
    parser.add_argument('--memory-gib', required=True, type=int)
    parser.add_argument('--time-limit', required=True, type=int)
    parser.add_argument('--results-dir', required=True)
    args = parser.parse_args(argv)
    root, benchmarks, instance_names = args.root, args.benchmarks, args.instances
    cores, memory, seconds = args.cpus, args.memory_gib, args.time_limit
    if min(cores, memory, seconds) < 1:
        raise ValueError("CPU_CORES·MEMORY_GIB·TIME_LIMIT_SECONDS는 양의 정수, "
                         "INSTANCES는 비어 있지 않은 배열이어야 합니다.")
    if not hasattr(os, "sched_getaffinity"):
        raise ValueError("이 스크립트의 CPU 제한은 Linux 환경이 필요합니다.")
    options = args.planner_option
    planner = root / args.planner
    if not planner.is_file() or not os.access(planner, os.X_OK):
        raise ValueError(f"실행 가능한 planner가 없습니다: {planner}")
    if len(benchmarks) > 1 and any(name in ALL_DOMAINS for name in benchmarks):
        raise ValueError('전체 선택은 단독으로 지정하세요.')
    inputs = [row for name in benchmarks for row in select_inputs(root, name, instance_names)]
    if len(set(inputs)) != len(inputs):
        raise ValueError('BENCHMARKS에 중복된 도메인이 있습니다.')
    names = list(dict.fromkeys(name for name, _, _ in inputs))
    batch = len(names) > 1 or benchmarks[0] in ALL_DOMAINS
    benchmark = '01_offline' if len(benchmarks) > 1 or benchmarks == ['all'] else benchmarks[0]

    cpu_ids = sorted(os.sched_getaffinity(0))[:cores]
    memory_bytes = memory * 1024**3
    output_root = root / args.results_dir
    output_root.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix=("01_offline" if batch else names[0]) + "_", dir=output_root))
    limits = dict(cpu_ids=cpu_ids, requested_cpu_cores=cores, memory_gib=memory,
                  memory_limit_kind="RLIMIT_AS", wall_seconds=seconds, cpu_seconds=seconds)
    summary = dict(benchmark=benchmark, benchmarks=names, limits=limits,
                   requested=[dict(benchmark=name, instance=p.stem) for name, _, p in inputs], runs=[])
    print(f"대상: {', '.join(names)} / {', '.join(instance_names)} ({len(inputs)}개 문제)", flush=True)
    print(f"제한: CPU {len(cpu_ids)}개 {cpu_ids}, 가상 메모리 {memory}GiB, "
          f"인스턴스당 {seconds}초", flush=True)
    print(f"결과: {output}", flush=True)

    def apply_limits():
        os.sched_setaffinity(0, cpu_ids)
        resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))
        resource.setrlimit(resource.RLIMIT_CPU, (seconds, seconds + 1))
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    def stop(process):
        # Planner와 그 자식 프로세스만 종료합니다.
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            return
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    exit_code = 0
    for name, domain, problem in inputs:
        command = [str(planner), *options, str(domain), str(problem)]
        destination = output / name if batch else output
        destination.mkdir(parents=True, exist_ok=True)
        log_path = destination / (problem.stem + ".log")
        label = f'{name}/{problem.stem}'
        print(f"\n[{label}] {shlex.join(command)}", flush=True)
        started = time.monotonic()
        process = None
        status, error = None, None
        with log_path.open("wb") as log:
            try:
                process = subprocess.Popen(command, cwd=root, stdin=subprocess.DEVNULL,
                                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                           start_new_session=True, preexec_fn=apply_limits)

                def copy_output():
                    try:
                        while True:
                            chunk = os.read(process.stdout.fileno(), 8192)
                            if not chunk:
                                break
                            log.write(chunk)
                            log.flush()
                            sys.stdout.buffer.write(chunk)
                            sys.stdout.buffer.flush()
                    finally:
                        process.stdout.close()

                reader = threading.Thread(target=copy_output, daemon=True)
                reader.start()
                try:
                    process.wait(timeout=seconds)
                except subprocess.TimeoutExpired:
                    status = "wall_time_limit"
                    stop(process)
                except KeyboardInterrupt:
                    status = "interrupted"
                    stop(process)
                reader.join()
            except (OSError, subprocess.SubprocessError) as exc:
                status, error = "launch_error", str(exc)

        log_text = log_path.read_text(errors="replace")
        returncode = process.returncode if process is not None else None
        if status is None:
            if returncode == -signal.SIGXCPU:
                status = "cpu_time_limit"
            elif returncode == 0 and "Solution Found" in log_text:
                status = "solved"
            elif returncode == 0:
                # OPTIC은 파싱 오류에서도 0을 반환할 수 있으므로 종료 코드만 믿지 않습니다.
                status = "no_solution_reported"
            else:
                status = "planner_failed"
        plan_lines = re.findall(r"^\d+(?:\.\d+)?:\s*\([^\n]+\)\s*\[[^\n]+\].*$",
                                log_text, re.MULTILINE)
        if status == "solved":
            (destination / (problem.stem + ".plan")).write_text("\n".join(plan_lines) + "\n")
        record = dict(benchmark=name, instance=problem.stem, status=status, returncode=returncode,
                      elapsed_seconds=round(time.monotonic() - started, 3), command=command,
                      planner_reported_seconds=re.findall(r"^; Time ([\d.]+)", log_text, re.MULTILINE),
                      action_count=len(plan_lines), log=str(log_path),
                      input_sha256={str(p): digest(p) for p in (domain, problem)})
        if error:
            record["error"] = error
        summary["runs"].append(record)
        if status == "interrupted":
            summary['interrupted'] = True
        (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
        print(f"\n[{label}] {status} / 경과 {record['elapsed_seconds']}초", flush=True)
        if error:
            print(error, file=sys.stderr)
        if status == "interrupted":
            return 130
        if status in ("wall_time_limit", "cpu_time_limit"):
            exit_code = 124
        elif status != "solved" and exit_code == 0:
            exit_code = 1
    print(f"\n실행 정보: {output / 'summary.json'}", flush=True)
    return exit_code


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        print(f"실행 설정 오류: {exc}", file=sys.stderr)
        sys.exit(1)
