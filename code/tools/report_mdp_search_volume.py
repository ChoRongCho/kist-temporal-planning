"""Summarize search simulations per decision in an MDP benchmark batch."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path


HEURISTIC_NAMES = {
    "ptrpg": "확률적 시간 완화 계획 그래프 (PTRPG)",
    "temporal_landmark": "Temporal Landmark",
    "optic": "시간 완화 계획 길이 (OPTIC 방식)",
    "sapa_min_slack": "최소 마감 여유 (Sapa Minimum Slack)",
    "lpg_time_threats": "시간 위협 수 (LPG-td Time Threats)",
    "til_relaxed": "TIL-Relaxed 휴리스틱",
    "sapa_maxspan": "최대 목표 도달 시간 (Sapa Max-Span)",
    "sapa_sumspan": "목표별 도달 시간의 합",
    "window_work": "시간 창을 고려한 완화 계획 길이",
    "duration_work": "완화 계획의 잔여 행동 시간 합 (Sapa Sum-Duration 방식)",
    "work_slack": "완화 계획 길이 × 최소 마감 여유 점수",
    "work_threats": "완화 계획 길이 × 시간 위협 점수",
    "work_til": "완화 계획 길이 × TIL-Relaxed 점수",
}


@dataclass
class SearchTotals:
    runs: int = 0
    decisions: int = 0
    simulations: int = 0
    timeouts: int = 0


def search_counts(result_path, result):
    if "search_simulations" in result:
        return result["decisions"], result["search_simulations"]

    # Older runs expose iteration counts in the decision responses.
    choices = [result.get("failed_decision")]
    trace_path = result_path.with_name("trace.jsonl")
    if trace_path.is_file():
        with trace_path.open(encoding="utf-8") as trace:
            choices.extend(json.loads(line).get("choice") for line in trace)
    counts = [choice["iterations"] for choice in choices if choice and "iterations" in choice]
    return len(counts), sum(counts)


def write_report(batch_dir):
    totals = {}
    for result_path in sorted(batch_dir.glob("seed*/*/*/*/result.json")):
        result = json.loads(result_path.read_text(encoding="utf-8"))
        heuristic = result.get("heuristic", result_path.parents[2].name)
        decisions, simulations = search_counts(result_path, result)
        entry = totals.setdefault(heuristic, SearchTotals())
        entry.runs += 1
        entry.decisions += decisions
        entry.simulations += simulations
        entry.timeouts += result["status"] == "decision_time_limit"

    lines = [
        "# MDP 휴리스틱별 탐색량",
        "",
        "결정당 평균은 모든 도메인과 seed에서 기록된 시뮬레이션 횟수의 합을 "
        "탐색 횟수가 기록된 결정 수로 나눈 값이다. 자동 이벤트와 탐색 횟수를 받지 못한 결정은 집계에서 제외한다.",
        "",
        "| 휴리스틱 | 실행 수 | 집계된 결정 수 | 누적 시뮬레이션 | 결정당 평균 시뮬레이션 | 응답 시간 초과 실행 수 |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for heuristic in dict.fromkeys([*HEURISTIC_NAMES, *totals]):
        if heuristic not in totals:
            continue
        entry = totals[heuristic]
        average = f"{entry.simulations / entry.decisions:,.2f}" if entry.decisions else "—"
        name = HEURISTIC_NAMES.get(heuristic, heuristic)
        lines.append(
            f"| {name} | {entry.runs:,} | {entry.decisions:,} | {entry.simulations:,} "
            f"| {average} | {entry.timeouts:,} |"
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
