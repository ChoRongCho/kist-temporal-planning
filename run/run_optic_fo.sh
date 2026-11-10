#!/usr/bin/env bash

# ===== 여기만 수정 =====
BENCHMARK="02_butler_fo"              # 02_butler_fo / 01_tomato_fo
# INSTANCES=("p1" "p2" "p3" "p4" "p5") # ("p1" "p2") / ("all")
INSTANCES=("p3") # ("p1" "p2") / ("all")
PLANNER="planners/optic-cplex"      # 프로젝트 기준 경로 또는 절대 경로
PLANNER_OPTIONS=(-N)               # Bash 배열. 예: (-N -h)
CPU_CORES=2                        # 현재 허용된 CPU 중 최대 이 개수에 affinity 설정
MEMORY_GB=12                       # planner 프로세스의 가상 주소 공간 상한, GiB
TIME_LIMIT_SECONDS=300             # 인스턴스당 실제 경과시간 및 CPU 시간 상한, 초
RESULTS_DIR="code/results/optic_fo" # 로그·계획·실행 정보 저장 위치
# =================================

set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
if ! command -v python3 >/dev/null 2>&1; then
  echo '실행하려면 Python 3가 필요합니다. 프로젝트 Docker 환경에서도 실행할 수 있습니다.' >&2
  exit 1
fi

# Python 표준 라이브러리로 자원을 제한하므로 taskset 등 추가 패키지가 필요 없습니다.
exec python3 - "$project_root" "$BENCHMARK" "$PLANNER" "$CPU_CORES" \
  "$MEMORY_GB" "$TIME_LIMIT_SECONDS" "$RESULTS_DIR" "${#INSTANCES[@]}" \
  "${INSTANCES[@]}" "${PLANNER_OPTIONS[@]}" <<'PY'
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


def main():
    root, benchmark, planner_name, cores, memory, seconds, results, count, *args = sys.argv[1:]
    root = Path(root)
    cores, memory, seconds, count = map(int, (cores, memory, seconds, count))
    if min(cores, memory, seconds, count) < 1:
        raise ValueError("CPU_CORES·MEMORY_GB·TIME_LIMIT_SECONDS는 양의 정수, "
                         "INSTANCES는 비어 있지 않은 배열이어야 합니다.")
    if not hasattr(os, "sched_getaffinity"):
        raise ValueError("이 스크립트의 CPU 제한은 Linux 환경이 필요합니다.")
    instance_names, options = args[:count], args[count:]
    planner = root / planner_name
    folder = root / "code/data/benchmarks" / benchmark
    domain = folder / "domain.pddl"
    if not planner.is_file() or not os.access(planner, os.X_OK):
        raise ValueError(f"실행 가능한 planner가 없습니다: {planner}")
    if not domain.is_file():
        raise ValueError(f"domain 파일이 없습니다: {domain}")
    if instance_names == ["all"]:
        problems = sorted((folder / "instance").glob("*.pddl"), key=lambda p: [
            (0, int(s)) if s.isdigit() else (1, s)
            for s in re.split(r"(\d+)", p.name)
        ])
    else:
        problems = [folder / "instance" / (n if n.endswith(".pddl") else n + ".pddl")
                    for n in instance_names]
    if not problems or any(not p.is_file() for p in problems):
        raise ValueError(f"인스턴스 경로를 확인하세요: {[str(p) for p in problems]}")
    if len(set(problems)) != len(problems):
        raise ValueError("INSTANCES에 중복된 인스턴스가 있습니다.")

    cpu_ids = sorted(os.sched_getaffinity(0))[:cores]
    memory_bytes = memory * 1024**3
    output_root = root / results
    output_root.mkdir(parents=True, exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix=benchmark + "_", dir=output_root))
    limits = dict(cpu_ids=cpu_ids, requested_cpu_cores=cores, memory_gib=memory,
                  memory_limit_kind="RLIMIT_AS", wall_seconds=seconds, cpu_seconds=seconds)
    summary = dict(benchmark=benchmark, limits=limits, runs=[])
    print(f"대상: {benchmark} / {', '.join(p.stem for p in problems)}", flush=True)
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
    for problem in problems:
        command = [str(planner), *options, str(domain), str(problem)]
        log_path = output / (problem.stem + ".log")
        print(f"\n[{problem.stem}] {shlex.join(command)}", flush=True)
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
            (output / (problem.stem + ".plan")).write_text("\n".join(plan_lines) + "\n")
        record = dict(instance=problem.stem, status=status, returncode=returncode,
                      elapsed_seconds=round(time.monotonic() - started, 3), command=command,
                      planner_reported_seconds=re.findall(r"^; Time ([\d.]+)", log_text, re.MULTILINE),
                      action_count=len(plan_lines), log=str(log_path),
                      input_sha256={str(p): digest(p) for p in (domain, problem)})
        if error:
            record["error"] = error
        summary["runs"].append(record)
        (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
        print(f"\n[{problem.stem}] {status} / 경과 {record['elapsed_seconds']}초", flush=True)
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


try:
    sys.exit(main())
except (ValueError, OSError) as exc:
    print(f"실행 설정 오류: {exc}", file=sys.stderr)
    sys.exit(1)
PY
