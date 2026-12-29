"""연습 2. Barman p1에서 완성된 잔을 들고 있고 serve만 남았다고 가정한다.

실패하면 같은 상태에서 즉시 재시도한다. 각 시도의 성공 확률은 같다.
이 연습에서는 성공 확률을 추정하므로 값이 클수록 유리하다.
"""

# ===== 여기만 수정 =====
START_TIMES = (55, 57, 59, 53)  # 마지막 53초는 세 번째 시도가 가능한 경우다.
DEADLINE = 60                   # 60초에 plate1이 닫힌다.
DURATION = 2                    # serve 한 번의 소요 시간(초)
P = 0.9                         # 한 번 시도했을 때의 성공 확률

# 첫 시도에서 성공할 확률, 첫 시도 실패 후 두 번째에 성공할 확률
WEIGHTS = (P, (1 - P) * P)
# ======================


def remaining_attempts(start):
    """종료 시각이 deadline보다 이른 시도만 센다."""
    if DURATION <= 0:
        raise ValueError("DURATION은 0보다 커야 합니다.")
    k = 0
    while start + (k + 1) * DURATION < DEADLINE:
        k += 1
    return k


def features(k):
    """i번째 시도까지 끝낼 수 있으면 해당 feature가 1이다."""
    return [int(k >= i) for i in range(1, len(WEIGHTS) + 1)]


def potential(k):
    """선택한 feature만 사용해 서빙 성공 확률을 추정한다."""
    return sum(w * z for w, z in zip(WEIGHTS, features(k)))


def exact_probability(k):
    """최소 한 번 성공할 확률은 1에서 k번 모두 실패할 확률을 뺀 값이다."""
    return 1 - (1 - P) ** k


def main():
    if not 0 <= P <= 1:
        raise ValueError("P는 0에서 1 사이의 확률이어야 합니다.")
    print(f"serve는 {DURATION}초가 걸리고 {DEADLINE}초 전에 끝나야 합니다.")
    print("k는 남은 시도 횟수입니다. h와 정확한 성공 확률을 비교합니다.\n")
    for start in START_TIMES:
        k = remaining_attempts(start)
        terms = [f"{w:.4g} × {z}" for w, z in zip(WEIGHTS, features(k))]
        formula = " + ".join(terms) or "0"
        print(
            f"{start}초  k={k}  h = {formula} = {potential(k):.2%}"
            f"    정확한 성공 확률 = {exact_probability(k):.2%}"
        )


if __name__ == "__main__":
    main()
