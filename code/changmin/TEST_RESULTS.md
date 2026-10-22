# 파일 입력 검증 기록

기존 `tp-mcts:local` Docker 이미지에서 원본 TP-MCTS와 `code/changmin`을 읽기 전용으로 마운트하여 실행했다. 네트워크 사용과 추가 의존성 설치는 없었다.

## 자동 비교 테스트

명령:

```bash
bash code/changmin/scripts/run_in_docker.sh
```

실행 결과:

```text
test_all_prob_conc_outcome_distributions_match ... ok
test_edit_initial_state_and_deadline_in_data ... ok
test_invalid_json_features_are_rejected ... ok
test_original_and_json_model_and_compilation_match ... ok
test_original_planner_solves_json_and_pddl_with_concurrency ... ok
test_pddl_matches_json_including_conditions_and_initial_state ... ok
test_seeded_real_mdp_samples_match ... ok
test_stn_durations_and_deadline_match ... ok
test_unsupported_pddl_is_rejected ... ok

Ran 9 tests in 1.647s
OK
```

확률 비교는 `got(a)`부터 `got(e)`까지의 전체 32가지 참·거짓 조합에서, 각 행동의 시작을 적용한 뒤 가능한 종료 결과를 열거한다. 행동 6개를 합쳐 192건을 비교했다. 실행 중인 행동의 모든 조합까지 열거한 검사는 아니다.

## JSON의 확률적 문제를 CLI에서 실행

입력: `data/prob_conc.json`, 의사결정당 탐색 시간 1초, seed 0, rootInterval.

초기화 결과:

```json
{
  "events": 12,
  "initial_true": [],
  "goals": ["got(a)", "got(b)", "got(c)", "got(d)"],
  "deadline": 12
}
```

관측한 실행에서는 `one`, `four`, `two`, `eight`를 시각 0에 시작했다. `two`는 첫 종료에서 목표 효과가 나오지 않아 시각 2에 다시 시작했다. 시각 4까지 `got(b)`, `got(c)`, `got(d)`가 참이 되었고, 시각 8에 `eight`가 종료되면서 모든 목표를 달성했다.

```json
{"success": 1, "makespan": 8}
```

이것은 한 번의 관측 결과이며 성공률 측정은 아니다. MCTS는 실제 계산 시간으로 탐색을 제한하고, 탐색과 실행이 난수열을 사용한다. 따라서 seed만으로 다른 실행 환경이나 시점의 결과까지 고정할 수는 없다.

## PDDL의 결정적 문제

입력: `data/two_jobs_domain.pddl`과 `data/two_jobs_problem.pddl`, 계획 마감시한 12초.

JSON과 PDDL 양쪽을 자동 테스트에서 원본 `plan()`에 전달하여 성공과 makespan 4초를 확인했다. 각 행동이 4초이므로 두 행동을 병렬로 실행한 결과다. 초기값에 더해 시작·유지·종료 조건과 시작·종료 효과의 일치도 별도로 비교했다. 별도 CLI 실행에서도 PDDL 문제의 성공과 makespan 4초를 확인했다.
