# LaTeX 문서 작성 규칙

- 각 섹션·소섹션 제목 다음에는 그 절의 목적과 다룰 내용을 설명하는 짧은 도입 문단을 둔다.
- 제목 직후에 하위 제목, 표, 그림, 목록만 배치하지 않는다. 도입은 제목을 반복하기보다 독자가 내용을 읽는 데 필요한 맥락을 설명한다.

## TP-MCTS 표기

TP-MCTS 실험 보고서에서 같은 개념에는 아래 표기를 사용한다. 설정표의 맨 왼쪽에 `Notation` 열을 두고, 각 기호의 값과 정의를 같은 행에 적는다. 값은 해당 실험에서 사용한 설정을 따른다. 탐색식의 표기는 [TP-MCTS 보고서의 실행 설정](tp-mcts-results/section/01_setup.tex)을 따른다.

휴리스틱 이름은 같은 보고서의 `Heuristic Definitions` 표에 정의한 짧은 영문 표기로 통일한다. 요약, 본문, 결과표와 부록 제목에 이 표기를 사용한다. 부록에는 각 이름의 의미와 계산식을 적는다.

공유용 TP-MCTS PDF에는 문서 내부 참조와 공개 자료 링크를 사용한다. 실행 설정과 지표 정의는 보고서에 적고, 로그 파일명과 저장소 경로는 작업 기록에 둔다.

| LaTeX 기호 | 의미 |
|---|---|
| `\tau_{\mathrm{search}}` | Decision time limit |
| `\tau_{\mathrm{resp}}` | Response timeout |
| `E_{\max}` | run당 실행 이벤트 상한 |
| `\tau_{\mathrm{run}}` | run 전체의 실제 경과시간 한도. 미설정은 `+\infty` |
| `d_{\max}` | 탐색 깊이 기준 |
| `c_{\mathrm{UCT}}` | UCT 탐색 상수 |
| `\gamma` | 할인율 |
| `(a^\star,t^\star)` | root에서 고른 action과 실행 시각 |
| `n_{\mathrm{CPU}}` | worker당 할당한 논리 CPU 수 |
| `M_{\max}` | C++ 프로세스 한 개의 가상 주소 공간 상한 |
