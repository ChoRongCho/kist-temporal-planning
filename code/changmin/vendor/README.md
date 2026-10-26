# 포함한 기반 코드

[TP-MCTS 공개 저장소](https://github.com/taliBerman5/TP_MCTS)의 수정된 `unified_planning` 패키지를 복사하여 보존했다. 일반 배포판의 Unified Planning으로 교체한 것이 아니다.

- `unified_planning/`: symbolic Problem·Fluent·Effect·타입·grounding·하위 STN 자료구조 등 기반 코드. 기존 알고리즘과 도메인 생성자도 원본 비교를 위해 보존한다.
- `runexpMain`: 데이터 변환에 사용한 공개 실험 설정의 사본.
- [source_sha256.json](source_sha256.json): 복사 시점의 원본 파일별 SHA-256. 키는 기존 저장소 기준 경로다.

실제 실행 진입점은 `main.py`이며, TP-MCTS의 탐색·상태 전이·STN plan·온라인 루프는 `scripts/` 구현을 사용한다. `scripts/tools/verify_instances.py`와 테스트는 이 폴더에 보존한 원본 알고리즘을 비교 대상으로 별도로 호출한다.

`unified_planning` 내부 파일은 복사한 원문을 유지했다. 원문의 저작권·라이선스 표기도 유지한다. 원본이 import 중 자체 실험 인자를 파싱하는 동작은 `scripts/_bootstrap.py`에서 초기화 인자를 분리하여 처리한다.
