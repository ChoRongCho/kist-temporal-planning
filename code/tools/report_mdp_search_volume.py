"""Summarize path-sampling iterations per decision by domain and heuristic."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path


DOMAIN_NAMES = {
    "tomato_fo": "Tomato",
    "butler_fo": "Butler",
    "barman_fo": "Barman",
    "cafe_fo": "Cafe",
    "machine_shop_fo": "Machine Shop",
    "prob_match_cellar_fo": "Prob Match Cellar",
}

HEURISTIC_NAMES = {
    "ptrpg": "확률적 시간 완화 계획 그래프 (PTRPG)",
    "temporal_landmark": "Temporal Landmark",
    "optic": "완화 계획 길이 점수 (OPTIC 방식)",
    "sapa_min_slack": "최소 마감 여유 점수 (Sapa Minimum Slack)",
    "lpg_time_threats": "시간 위협 수 (LPG-td Time Threats)",
    "til_relaxed": "TIL-Relaxed 휴리스틱",
    "sapa_maxspan": "최대 목표 도달 시간 (Sapa Max-Span)",
    "sapa_sumspan": "목표별 도달 시간의 합",
    "window_work": "완화 계획 길이 점수 (시간 창 반영)",
    "duration_work": "완화 계획의 잔여 행동 시간 합 (Sapa Sum-Duration 방식)",
    "work_slack": "완화 계획 길이 점수 × 최소 마감 여유 점수",
    "work_threats": "완화 계획 길이 점수 × 시간 위협 점수",
    "work_til": "완화 계획 길이 점수 × TIL-Relaxed 점수",
}


@dataclass
class SearchTotals:
    runs: int = 0
    action_length: int = 0
    iterations: int = 0


def completed_iterations(choice):
    if not choice or choice.get("actions") == [] or choice.get("root_visits") == 0:
        return 0
    return choice.get("iterations", 0)


def search_counts(result_path, result):
    failed = result.get("failed_decision")
    if "search_simulations" in result:
        decisions = result["decisions"]
        simulations = result["search_simulations"]
        if failed and not completed_iterations(failed):
            # Older binaries counted repeated visits to an empty root.
            decisions -= 1
            simulations -= failed.get("iterations", 0)
        return decisions, simulations

    # Older runs expose iteration counts in the decision responses.
    simulations = completed_iterations(failed)
    decisions = int(simulations > 0)
    trace_path = result_path.with_name("trace.jsonl")
    if trace_path.is_file():
        with trace_path.open(encoding="utf-8") as trace:
            for line in trace:
                iterations = completed_iterations(json.loads(line).get("choice"))
                decisions += iterations > 0
                simulations += iterations
    return decisions, simulations


def write_report(batch_dir):
    totals = {}
    for result_path in sorted(batch_dir.glob("seed*/*/*/*/result.json")):
        result = json.loads(result_path.read_text(encoding="utf-8"))
        domain = result.get("benchmark", result_path.parents[1].name)
        heuristic = result.get("heuristic", result_path.parents[2].name)
        decisions, simulations = search_counts(result_path, result)
        domain_totals = totals.setdefault(domain, {})
        entry = domain_totals.setdefault(heuristic, SearchTotals())
        entry.runs += 1
        entry.action_length += decisions
        entry.iterations += simulations

    lines = [
        "# MDP 도메인별 탐색량",
        "",
        "각 행은 같은 도메인과 휴리스틱의 run을 모아 계산한다. run은 instance를 seed 하나로 시작해 종료할 때까지의 실험 한 번이다.",
        "",
        "- **Action length per run**은 run 하나에 포함된 decision 수의 평균이다. 행동 시작과 종료를 플래너가 각각 선택하면 두 번으로 센다.",
        "- **Path-sampling iterations per run**은 한 run의 모든 decision에서 수행한 path-sampling iteration 수의 합을 run별로 평균 낸 값이다.",
        "- **Path-sampling iterations per decision**은 `전체 path-sampling iteration 수 ÷ 전체 action length`다.",
        "",
        "자동 이벤트와 path-sampling iteration 수가 0이거나 기록되지 않은 호출은 집계에서 제외한다.",
    ]
    for domain in dict.fromkeys([*DOMAIN_NAMES, *totals]):
        if domain not in totals:
            continue
        lines.extend((
            "", f"## {DOMAIN_NAMES.get(domain, domain)}", "",
            "| 휴리스틱 | Action length per run | Path-sampling iterations per run | Path-sampling iterations per decision |",
            "| --- | ---: | ---: | ---: |",
        ))
        domain_totals = totals[domain]
        for heuristic in dict.fromkeys([*HEURISTIC_NAMES, *domain_totals]):
            if heuristic not in domain_totals:
                continue
            entry = domain_totals[heuristic]
            average = f"{entry.iterations / entry.action_length:,.2f}" if entry.action_length else "—"
            name = HEURISTIC_NAMES.get(heuristic, heuristic)
            lines.append(
                f"| {name} | {entry.action_length / entry.runs:,.2f} "
                f"| {entry.iterations / entry.runs:,.2f} | {average} |"
            )
    if not totals:
        lines.extend(("", "집계할 실행 결과가 아직 없다."))
    output = batch_dir / "search_volume.md"
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch_dir", type=Path)
    args = parser.parse_args()
    if not args.batch_dir.is_dir():
        parser.error(f"Batch directory does not exist: {args.batch_dir}")
    write_report(args.batch_dir)
