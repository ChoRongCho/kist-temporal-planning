# 02_HOPS — 사건 후 single-outcome 재계획

논문 원문: [HOPS_2024.pdf](HOPS_2024.pdf) · [7편 통합 리뷰](../../../asset/docs/03_review/10_온라인_계획_baseline_7편_통합_리뷰.md).

[논문 리뷰](../../../asset/docs/02_literature/11_Online_Stochastic_Exogenous_Planning/review.md#paper-e11) · [전체 실행 안내](../../README.md) · [알고리즘](hops/planner.py)

이 폴더는 HOPS의 **결과 확률 학습 → single-outcome compilation → deterministic planning → 관측 불일치/event 후 재계획** 전략을 공통 temporal 환경에 구현한 baseline 변형이다. 다른 두 baseline의 MCTS를 호출하는 wrapper가 아니다.

- 각 state-conditional outcome group에서 ε-greedy로 한 outcome을 고정한다.
- 관측한 outcome 빈도로 Dirichlet prior `alpha_i=2`의 MAP `(n_i+1)/(N+K)`를 갱신한다.
- Delete-relaxation forward graph와 achiever의 backward extraction으로 얻은 relaxed-plan 크기로 temporal best-first search를 안내한다.
- 예측한 후속 상태와 실제 상태가 같으면 계획 suffix를 유지한다. 사건 revision·새 goal·예상 밖 결과가 있으면 재계획한다.
- Compilation이 실패 outcome만 남겨 relaxed dead end가 되면, active action은 기다리고 idle일 때 가능한 start를 시도하는 공개된 reactive fallback을 사용한다.

원 논문의 FF executable과 Normal prior 기반 학습을 그대로 이식한 것은 아니다. 현재 구현은 temporal state search와 Dirichlet MAP을 사용한다. 이 차이는 실험에서 `HOPS-temporal-adaptation`으로 기록한다. 원본 HOPS/ARIAC 실험의 재현·성능으로 인용하지 않는다.

```bash
python3 code/reference/02_HOPS/main.py --search-time 1 --iterations 1000 --epsilon 0.1
python3 code/reference/02_HOPS/main.py \
  --scenario code/data/baselines/continue_better.json
```

기본 출력은 `02_HOPS/logs/`에 저장한다. 모든 CLI 옵션·공통 입력·중단 실행 의미는 [공통 안내](../00_changmin/baseline_runtime/README.md)에 있다. 단일 결과 compilation이 stochastic 성공 가능성을 놓칠 수 있고 제한된 예산의 휴리스틱 탐색에 완전성·최적성 보장은 없다.
