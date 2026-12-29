"""연습 1. 같은 잔을 든 상태에서 leave와 serve의 예상 비용을 비교한다.

음료는 이미 완성됐다. 여기서는 모든 행동이 성공하고 시간 제한도 없다고 둔다.
"""

# ===== 여기만 수정 =====
# 처음에는 둘 다 0으로 바꿔 보고, 다음에는 한 번에 하나씩 바꿔 보자.
W_TABLE = 2       # 잔이 테이블에 있으면 더하는 비용(초)
W_UNSERVED = 2    # 아직 서빙하지 않았으면 더하는 비용(초)
# ======================

# 상태마다 달라지는 fact만 남겼다. 잔은 하나이고, plate에 올리면 목표 달성이다.
STATES = {
    "A": {"ontable"},
    "B": {"holding"},
    "G": {"on-plate"},
}

# (현재 상태, action, 소요 시간, 다음 상태)
TRANSITIONS = [
    ("A", "grasp", 2, "B"),
    ("B", "leave", 2, "A"),
    ("B", "serve", 2, "G"),
]


def features(state):
    """상태의 두 조건을 각각 참이면 1, 거짓이면 0으로 바꾼다."""
    facts = STATES[state]
    on_table = int("ontable" in facts)
    unserved = int("on-plate" not in facts)
    return on_table, unserved


def potential(state):
    """h(s)는 목표까지 남은 시간을 초 단위로 추정한다."""
    on_table, unserved = features(state)
    return W_TABLE * on_table + W_UNSERVED * unserved


def main():
    print("1. 상태별 h(s) 계산")
    for state in STATES:
        x, y = features(state)
        print(f"h({state}) = {W_TABLE} × {x} + {W_UNSERVED} × {y} = {potential(state)}초")

    print("\n2. B에서 각 행동의 소요 시간에 다음 상태의 h를 더합니다.")
    costs = {}
    for state, action, duration, successor in TRANSITIONS:
        if state == "B":
            remaining = potential(successor)
            costs[action] = duration + remaining
            print(f"{action} → {successor}    {duration} + {remaining} = {costs[action]}초")

    # 먼저 나온 action을 무조건 고르면 휴리스틱이 둘을 구별하지 못한 사실이 가려진다.
    best = min(costs.values())
    winners = [action for action, cost in costs.items() if cost == best]
    if len(winners) == 1:
        print(f"{winners[0]}의 예상 비용이 가장 낮습니다.")
    else:
        print(f"{', '.join(winners)} 모두 {best}초로 동점입니다.")

    print("\n3. Consistency 검사. 한 번의 행동으로 h가 줄어든 양은 소요 시간 이하여야 한다.")
    for state, action, duration, successor in TRANSITIONS:
        decrease = potential(state) - potential(successor)
        result = "통과" if decrease <= duration else "위반"
        print(
            f"{action}    h({state}) - h({successor}) = {decrease}초, "
            f"소요 시간 {duration}초 → {result}"
        )


if __name__ == "__main__":
    main()
