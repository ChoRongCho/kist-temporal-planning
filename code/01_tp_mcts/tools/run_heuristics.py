"""Run the same TP-MCTS settings for each selected heuristic, benchmark and seed."""
import argparse
import csv
from collections import Counter
from importlib import import_module
import json
import math
import sys
import tempfile
from pathlib import Path

PLANNER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLANNER))
from tp_mcts_cpp import pddl_runner, yaml_runner
from tp_mcts_cpp.experiment_selection import (
    HISTORICAL, PAPER, REGISTERED, add_selection_arguments, selected_heuristics, selected_seeds,
)
from tp_mcts_cpp.native_binary import probe_online_binary
from tp_mcts_cpp.pddl_adapter import InputError


ROOT = PLANNER.parents[1]
STAGES = {"mdp": "02_mdp", "pddl": "01_offline"}


def show_heuristics():
    names = {"ptrpg": "Probabilistic Temporal Relaxed Planning Graph", "optic": "OPTIC Relaxed Plan Length",
             "til_relaxed": "TIL-Relaxed", "sapa_maxspan": "Sapa Max-Span",
             "sapa_sumduration": "Sapa Sum-Duration", "sapa_min_slack": "Sapa Minimum Slack"}
    print("이름                휴리스틱                                        입력")
    for key in PAPER["pddl"]:
        inputs = "mdp, pddl" if key in PAPER["mdp"] else "pddl"
        if key.startswith("sapa_"):
            inputs += " (결정론적 명제 입력만)"
        print(f"{key:18}  {names[key]:46}  {inputs}")
    print("mdp = benchmark/02_mdp (확률적 전이), pddl = benchmark/01_offline (결정론적 전이)")
    print(f"all은 해당 입력에 등록된 전체 휴리스틱을 선택합니다 (mdp {len(REGISTERED['mdp'])}종, pddl {len(REGISTERED['pddl'])}종).")
    print("paper는 선택한 입력에 등록된 위 휴리스틱을 실행합니다.")
    print("  현재 여섯 MDP에서 PTRPG는 확률적 효과를 사용합니다. Sapa 3종은 결정론적 명제 모델만 지원합니다.")
    print("  optic은 OPTIC, til_relaxed는 COLIN-TRH와 표준 COLIN이 필요합니다.")
    print("  Machine Shop과 Prob Match Cellar p1의 PDDL3 within 조건은 현재 입력기에서 미지원입니다.")
    print("Temporal Landmarks와 LPG-td TimeThreats의 원 논문 계산은 TP-MCTS 탐색에 아직 연결되지 않았습니다.")
    print("mdp legacy · 과거 비교 13종 (각 이름으로 개별 실행 가능)")
    print(" ", " ".join(HISTORICAL))
    print("별도 과거 변환은 legacy:sapa_deadline_minus_slack입니다.")


def selected_problems(parser, args):
    names = yaml_runner.BENCHMARKS if args.benchmarks == ["all"] else args.benchmarks
    problems = []
    for name in names:
        folder = ROOT / "benchmark" / STAGES[args.stage] / Path(yaml_runner.BENCHMARK_FOLDERS[name]).name
        suffix = "yaml" if args.stage == "mdp" and name not in yaml_runner.PAPER_BENCHMARKS else "pddl"
        available = {p.stem: p for p in sorted((folder/"instance").glob(f"p[0-9]*.{suffix}"))}
        instances = list(available) if args.instances == ["all"] else args.instances
        if not instances:
            parser.error(f"{folder}에 instance가 없습니다.")
        for instance in instances:
            if instance not in available:
                parser.error(f"{folder.name}/{instance} 입력이 없습니다. 선택 가능: {' '.join(available)}")
            problems.append((name, available[instance]))
    return problems


def run_case(args, heuristic, seed, name, problem, output):
    trace = ["--native-trace"] if args.native_trace else []
    if args.stage == "mdp":
        options = yaml_runner.parse_arguments([
            "--heuristic", heuristic, "--seed", str(seed), "--planning-time", str(args.planning_time),
            "--iterations", str(args.iterations), "--steps", str(args.steps), "--decision-limit", str(args.decision_limit),
            "--cpus", str(args.cpus), "--memory-gib", str(args.memory_gib), "--depth", str(args.depth),
            "--selection-type", args.selection_type, "--exploration", str(args.exploration),
            "--discount", str(args.discount), "--evaluation-horizon", str(args.evaluation_horizon), *trace,
        ])
        return yaml_runner.run_one(options, name, problem.stem, output)

    command = [
        "--online", "--heuristic", heuristic, "--seed", str(seed), "--problem", str(problem),
        "--output", str(output), "--no-episode-limit", "--search-time", str(args.planning_time),
        "--decision-limit", str(args.decision_limit), "--max-steps", str(args.steps),
        "--cpu-cores", str(args.cpus), "--memory-gb", str(args.memory_gib), "--search-depth", str(args.depth),
        "--selection-type", args.selection_type, "--exploration-constant", str(args.exploration), *trace,
    ]
    if args.evaluate_initial:
        command.append("--evaluate-initial")
    if args.iterations:
        command.extend(("--search-iterations", str(args.iterations)))
    pddl_runner.main(command)
    return json.loads((output/"result.json").read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(prog="run/run_mdp.sh",
                                     usage="%(prog)s [mdp|pddl] [all|paper|legacy|HEURISTIC ...] [options]",
                                     description="같은 설정으로 각 휴리스틱을 선택한 도메인과 seed에 적용합니다.")
    parser.add_argument("stage", choices=STAGES)
    add_selection_arguments(parser, heuristic="paper", seed=1)
    parser.add_argument("--benchmarks", type=yaml_runner.benchmark_name, nargs="+", choices=(*yaml_runner.BENCHMARKS, "all"), default=["all"])
    parser.add_argument("--instances", nargs="+", default=["p1"])
    parser.add_argument("--planning-time", type=float, default=5)
    parser.add_argument("--decision-limit", type=float, default=10)
    parser.add_argument("--steps", type=int, default=200)
    parser.add_argument("--iterations", type=int, default=0, help="Fixed path sampling iterations per decision. 0 uses --planning-time.")
    parser.add_argument("--depth", type=int, default=40)
    parser.add_argument("--selection-type", choices=yaml_runner.SELECTION_MODES, default="rootInterval")
    parser.add_argument("--exploration", type=float, default=10)
    parser.add_argument("--native-trace", action="store_true")
    parser.add_argument("--discount", type=float, help="MDP only.")
    parser.add_argument("--evaluation-horizon", type=float, help="MDP only, for tasks without a deadline.")
    parser.add_argument("--cpus", type=int, default=1)
    parser.add_argument("--memory-gib", type=int, default=12)
    parser.add_argument("--results-dir", type=Path, default=ROOT/"results/tp_mcts_heuristics",
                        help="Parent directory. Each invocation creates a new run directory.")
    parser.add_argument("--evaluate-initial", action="store_true", help="PDDL only. Record the initial h and score.")
    parser.add_argument("--list", action="store_true", help="List heuristics and input support.")
    parser.add_argument("--resolve-selection", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--dry-run", action="store_true", help="Show the selected inputs and run count.")
    args = parser.parse_args()
    if args.list:
        show_heuristics()
        return 0
    heuristics = selected_heuristics(parser, args.stage, args.heuristics)
    args.seeds = selected_seeds(parser, args.seeds)
    if args.resolve_selection:
        print(json.dumps({"heuristics": heuristics, "seeds": args.seeds}))
        return 0
    if args.stage == "mdp":
        native_defaults = yaml_runner.parse_arguments([])
        if args.discount is None:
            args.discount = native_defaults.discount
        if args.evaluation_horizon is None:
            args.evaluation_horizon = native_defaults.evaluation_horizon
        if not 0 <= args.discount <= 1 or not (math.isfinite(args.evaluation_horizon) and args.evaluation_horizon > 0):
            parser.error("discount는 0~1, evaluation-horizon은 양의 유한한 값이어야 합니다.")
    elif args.discount is not None or args.evaluation_horizon is not None or args.selection_type == "rootIntervalConditional":
        parser.error("--discount, --evaluation-horizon, rootIntervalConditional은 mdp에서 사용하세요.")
    for items in (args.benchmarks, args.instances):
        if len(set(items)) != len(items) or ("all" in items and len(items) != 1):
            parser.error("중복 항목을 제거하고 all은 단독으로 지정하세요.")
    if args.iterations < 0 or min(args.steps, args.depth, args.cpus, args.memory_gib) < 1:
        parser.error("iterations는 0 이상, steps·depth·cpus·memory-gib는 1 이상이어야 합니다.")
    if not all(math.isfinite(t) and t > 0 for t in (args.planning_time, args.decision_limit)):
        parser.error("시간 제한은 양의 유한한 값이어야 합니다.")
    if args.evaluate_initial and args.stage != "pddl":
        parser.error("--evaluate-initial은 pddl에서 사용하세요.")
    problems = selected_problems(parser, args)
    total = len(heuristics) * len(problems) * len(args.seeds)
    print(f"TP-MCTS · {STAGES[args.stage]} · 휴리스틱 {len(heuristics)}종 × 문제 {len(problems)}개 × seed {len(args.seeds)}개 = {total}건")
    print("휴리스틱:", ", ".join(heuristics))
    print("문제:", ", ".join(f"{p.parents[1].name}/{p.stem}" for _, p in problems))
    print("seed:", ", ".join(map(str, args.seeds)), flush=True)
    if args.evaluate_initial:
        print("초기 상태 h 평가")
    else:
        time_or_iterations = f"{args.iterations} iterations" if args.iterations else f"{args.planning_time:g}초"
        print(f"탐색 {time_or_iterations}/decision · 응답 상한 {args.decision_limit:g}초 · run당 최대 {args.steps} events")
    if args.stage == "mdp" and any(h.startswith("sapa_") for h in heuristics):
        print("Sapa 3종은 결정론적 명제 입력을 지원합니다. 모델이 범위를 벗어나면 unsupported_input에 사유를 기록합니다.")
    if args.dry_run:
        return 0
    try:
        probe_online_binary()
        if args.stage == "pddl":
            for module in ("networkx", "numpy"):
                import_module(module)
        elif any(name not in yaml_runner.PAPER_BENCHMARKS for name, _ in problems):
            import_module("yaml")
    except ImportError as error:
        requirements = PLANNER/"requirements-pddl.txt" if args.stage == "pddl" else ROOT/"requirements.txt"
        parser.error(f"{error}. 현재 Python에 설치하세요: {sys.executable} -m pip install -r {requirements}")
    except InputError as error:
        parser.error(str(error))
    args.results_dir.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix=f"{args.stage}_", dir=args.results_dir)).resolve()
    settings = dict(vars(args), results_dir=str(root), heuristics=heuristics,
                    problems=[str(p.relative_to(ROOT)) for _, p in problems])
    (root/"settings.json").write_text(json.dumps(settings, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"결과: {root}", flush=True)
    outcomes = Counter()
    index = 0
    with (root/"summary.csv").open("w", newline="", encoding="utf-8") as stream:
        rows = csv.writer(stream)
        rows.writerow(("input", "heuristic", "domain", "instance", "seed", "status", "raw_h", "score", "reason", "result"))
        for heuristic in heuristics:
            for seed in args.seeds:
                for name, problem in problems:
                    index += 1
                    folder = problem.parents[1].name
                    output = root/heuristic/f"seed{seed}"/folder/problem.stem
                    print(f"[{index}/{total}] {heuristic} · {folder}/{problem.stem} · seed {seed}", flush=True)
                    report = run_case(args, heuristic, seed, name, problem, output)
                    status = report["status"]
                    outcomes[status] += 1
                    initial = report.get("initial_heuristic", {})
                    rows.writerow((args.stage, heuristic, folder, problem.stem, seed, status, initial.get("raw"),
                                   initial.get("score"), report.get("reason", ""), (output/"result.json").relative_to(root)))
                    stream.flush()
                    if status == "interrupted":
                        return 130
    print("종료 상태:", ", ".join(f"{status} {n}건" for status, n in sorted(outcomes.items())))
    print(f"요약: {root/'summary.csv'}")
    return 0 if set(outcomes) <= {"solved", "heuristic_evaluated"} else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        raise SystemExit(130)
