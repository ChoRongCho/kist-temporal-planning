# Cafe MDP — 쟁반 서빙

쟁반 서빙 문제 p1–p3을 `temporal-mdp-v1`로 표현한다. 배치 1의 `reachable` fact로 손마다 닿을 수 있는 물체와 위치를 지정한다. [Offline](../../01_offline/04_cafe/README.md) · [POMDP](../../03_pomdp/04_cafe/README.md)

| 문제 | 컵 | 쿠키 | 티슈 |
| --- | ---: | ---: | ---: |
| p1 | 1 | 1 | 1 |
| p2 | 1 | 3 | 1 |
| p3 | 2 | 2 | 1 |

각 컵은 반대 팔이 지지하는 동안의 빠른 젓기 2초와 느린 젓기 6초를 마쳐야 집을 수 있다. 쿠키와 티슈는 `pick`으로, 컵은 `pick-cup`으로 집는다. `place`로 쟁반에 놓거나 중간 받침에서 반대 팔에 전달한다. 주문한 물체가 모두 쟁반에 있고 양손이 비면 종료한다. [행동과 확률 효과](domain.yaml)

```bash
./run/run_mdp.sh --benchmarks 4 --instances all --check-input
./run/run_mdp.sh --benchmarks 4 --instances p1
```

이전 Cafe 실험에 사용한 젓기·냅킨 모델은 [참조 입력](../../reference/cafe_stir_mdp/domain.yaml)에서 확인할 수 있다.
