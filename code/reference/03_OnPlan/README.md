# 03_OnPlan — 매 결정 primitive UCT 재탐색

논문 원문: [OnPlan.pdf](OnPlan.pdf) · [7편 통합 리뷰](../../../asset/docs/03_review/10_온라인_계획_baseline_7편_통합_리뷰.md).

[논문 리뷰](../../../asset/docs/02_literature/11_Online_Stochastic_Exogenous_Planning/review.md#paper-e02) · [전체 실행 안내](../../README.md) · [알고리즘](onplan/planner.py)

OnPlan의 시뮬레이션 기반 online decision loop를 **primitive temporal command에 대한 UCT**로 구현한 baseline 변형이다.

- 상태 node에서 아직 방문하지 않은 command를 확장하고, 방문 후에는 UCB로 선택한다.
- 선택한 command의 결과는 action 확률 모델로 샘플링한다. 같은 command의 서로 다른 successor를 chance children으로 구분한다.
- Random rollout 후 goal-success utility를 역전파한다. Depth cutoff는 만족한 goal literal 비율의 bounded estimate를 사용한다. 실패는 0, 최종 성공은 1이다.
- 매 결정 관측 상태에서 새 tree를 만든다. 미래 event tape는 rollout에 넣지 않는다.
- `start`·`interrupt`·`wait`를 직접 탐색하므로 RAE의 methods 입력이나 HOPS의 deterministic compilation을 사용하지 않는다.

원 OnPlan의 전체 프레임워크·연속 공간 CE planner·기존 전략 통계 재사용을 재현한 것은 아니다. 원 단위시간 rescue 실험에 공통 duration·cleanup·재시작 의미와 goal utility를 추가한 구현이므로 `OnPlan-UCT-temporal-adaptation`으로 기록한다. PTRPG나 STN interval backup은 사용하지 않는다.

```bash
python3 code/reference/03_OnPlan/main.py --search-time 1 --iterations 1000 --depth 60
python3 code/reference/03_OnPlan/main.py \
  --scenario code/data/baselines/continue_better.json
```

기본 출력은 `03_OnPlan/logs/`다. 한 번의 성공은 일반 성능 보장이 아니다. Sparse goal·random rollout·작은 예산에서는 유효한 중단/재시작 경로를 못 찾을 수 있다. 공통 입력과 시간·사건 규칙은 [공통 환경](../00_changmin/baseline_runtime/README.md)을 따른다.
