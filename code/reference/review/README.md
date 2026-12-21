# TP-MCTS 방법론 코드 리뷰

문제가 어디서 만들어지는지는 [문제 생성과 초기화](TP_MCTS_문제생성과초기화.md)에서, 그 입력으로 다음 행동을 고르는 과정은 [작은 예제로 코드를 따라가는 본문](TP_MCTS_방법론_코드리뷰.md)에서 읽는다.

- [문제 생성과 초기화](TP_MCTS_문제생성과초기화.md): 객체·행동·목표의 생성, 초기 상태의 기본값과 명시 값, 초기 STN의 제약을 실제 도메인으로 따라간다. 문제를 수정할 위치도 정리했다.
- [작은 예제로 코드 따라가기](TP_MCTS_방법론_코드리뷰.md): 문제 입력부터 다음 행동의 시각을 고를 때까지 한 흐름으로 읽는 본문.
- [함수별 참조](TP_MCTS_함수별_참조.md): 파일 위치, 전체 호출 관계, 세부 수식과 논문·구현 차이를 찾아보는 부록.
- [초기 입력 점검 스크립트](inspect_problem.py): 탐색 전에 생성된 문제, 변환 후 초기 상태·STN, 루트 후보를 출력한다.
- [추적 스크립트](trace_tp_mcts.py): 원본 클래스로 작은 문제를 구성하여 STN 구간 변화와 pruning, 구간별 값 누적 및 실제 계획 루프를 확인한다. `--tests`를 주면 기존 STN·LinkedList 테스트도 실행한다.
- [원문 PDF](../../../asset/docs/02_literature/13_Online_PO_Temporal_Heuristics/papers/H10_2025_TP_MCTS_Online_Planning_Stochastic_Durative_Actions.pdf) · [전체 한글 번역](../../../asset/docs/02_literature/10_Temporal_and_Belief_Planning/04_2025_Berman_TP_MCTS_한글번역.md).

## 읽는 순서

문제 생성과 초기화 → 작은 예제로 코드 따라가기 순서로 읽는다. 각 단계는 **현재 상황 → 짧은 코드 → 바뀐 값 → 다음 단계가 필요한 이유**로 이어진다. 함수별 참조는 소스 위치나 수치 처리를 더 확인하고 싶을 때 사용한다.

## 추적 실행

기존 `tp-mcts:local` Docker 이미지를 사용한다. 프로젝트 루트에서 실행한다.

```bash
docker run --rm --network none --read-only \
  --mount "type=bind,source=$PWD/code/reference/01_TP_MCTS,target=/app,readonly" \
  --mount "type=bind,source=$PWD/code/reference/review,target=/review,readonly" \
  tp-mcts:local python3 /review/trace_tp_mcts.py --tests
```

원본 코드를 `/app`에서 import하고, 리뷰 스크립트만 `/review`에서 실행한다. 의존성은 원본 저장소의 [requirements-docker.txt](../01_TP_MCTS/requirements-docker.txt)에 정리되어 있다. Python에서 직접 실행하려면 이 의존성들이 준비된 환경에서 `python3 code/reference/review/trace_tp_mcts.py --tests`를 사용한다.

초기 문제만 확인하려면 위 명령의 `python3 /review/trace_tp_mcts.py --tests`를 `python3 /review/inspect_problem.py --domain prob_conc --garbage_amount 2 --deadline 12`로 바꾼다. NASA Rover 점검 인자와 실제 출력 값은 [문제 생성 문서](TP_MCTS_문제생성과초기화.md)에 있다.

원본 패키지는 import 중 실험용 명령행 인자를 파싱한다. 추적 스크립트는 자신의 `--tests` 인자를 먼저 보관하고 `sys.argv`를 비운 뒤 원본을 import한다. 기존 테스트를 `python -m unittest 모듈명`으로 바로 호출할 때의 인자 충돌을 피하기 위한 처리다.
