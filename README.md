# Temporal Planning for Robotics

실제 시간, 동시 작업, 실행 중 관측과 불확실성, 멀티로봇 작업 할당·스케줄링을 다루는 연구 공간이다. 현재는 temporal planning의 기본 모델과 기존 연구를 공부하고, 가사·로봇 환경에 적용할 때의 가정과 한계를 비교하는 단계다.

## 프로젝트 공통 Docker 환경

[Docker 설정·오류 해결 레시피](docs/DOCKER_RECIPE.md): 수정 파일, 최종 구성, 실행·재빌드 방법과 작업 중 발생한 오류 기록.

호스트에 Docker를 설치하고 daemon을 실행한 뒤, 프로젝트 루트에서 실행한다.

```bash
./run_docker.sh
```

Docker 소켓의 `permission denied` 오류가 나면 스크립트가 `sudo docker`로 재시도한다. 요청되면 호스트 사용자 비밀번호를 입력한다. 컨테이너 실행 UID/GID는 원래 사용자를 유지한다. Daemon 중지 등 다른 연결 오류는 실제 오류 메시지를 출력하고 종료한다.

컨테이너 전체의 기본 자원 한도는 **CPU 2코어 상당·메모리 12GiB·추가 swap 없음**이다. 이미지 재빌드 없이 다음 컨테이너 실행부터 적용한다. `TEMPORAL_DOCKER_CPUS=1 ./run_docker.sh`로 CPU 한도를 1코어 상당으로 바꿀 수 있고, 메모리는 `TEMPORAL_DOCKER_MEMORY`로 지정한다. 이미 실행 중인 컨테이너는 별도로 `docker update`하거나 종료 후 재접속해야 한다. 자세한 확인·변경 명령은 [Docker 레시피](docs/DOCKER_RECIPE.md#자원-제한과-현재-실행에-적용하기)에 있다.

프로젝트 전체가 사용하는 `kist-temporal:local` 이미지가 없을 때만 빌드하고 Bash로 들어간다. 이후에는 기존 이미지로 바로 진입한다. 처음에는 이미지·패키지 다운로드에 네트워크가 필요하다. Dockerfile·의존성 또는 호스트 UID/GID가 바뀌면 `./run_docker.sh --rebuild`로 갱신한다. 일반 코드·데이터 수정에는 재빌드가 필요 없다. 컨테이너의 `/workspace`가 프로젝트 루트이며 코드·데이터·문서·planner·실험 결과를 모두 같은 경로에서 사용한다. 파일 변경과 결과는 호스트에 유지되고, Linux에서는 실행한 사용자의 UID/GID로 파일을 생성한다. `exit`으로 나오면 컨테이너를 제거한다.

```bash
# 컨테이너 안에서, 프로젝트 루트 기준으로 실행
python3 code/00_changmin/main.py --instance paper/03_hosting_1 --solve
python3 code/compare_baselines.py --instance paper/03_hosting_1 --search-time 1
python3 -m unittest discover -s code/tests -v

# 호스트에서 명령 하나만 실행한 뒤 종료할 수도 있다
./run_docker.sh python3 code/compare_baselines.py --check-input
./run_docker.sh python3 -m unittest discover -s code/05_MRTA/tests -v
```

컨테이너 안에서는 각 Python 진입점을 직접 실행한다. `compare_baselines.py --docker`나 baseline별 Docker 도우미는 기존 개별 이미지용 경로이므로 공통 환경에서는 사용하지 않는다. Docker socket을 컨테이너에 연결할 필요도 없다.

공통 의존성은 루트 `requirements.txt`에서 관리한다. Python 3.10, TP-MCTS의 NumPy·NetworkX·dill, PO YAML 입력용 PyYAML, 문헌 도구의 requests를 포함하고 기본 Bash로 진입한다. 수정된 Unified Planning은 저장소에 포함된 버전을 사용한다. 현재 MRTA Python 구현은 MATLAB·Octave 없이 실행한다. Debian 저장소 통신 오류가 baseline 실행을 막지 않도록 APT 설치 단계는 사용하지 않는다. Git·curl·Poppler가 필요한 문헌 수집·PDF 도구는 해당 도구가 설치된 호스트에서 실행한다. 별도 원본 MATLAB 실행 환경과 LaTeX 조판 환경은 포함하지 않는다. 각 baseline의 `unsupported`·`unimplemented` 범위는 [코드 설명](code/README.md)을 따른다.

스크립트는 다른 디렉터리에서 호출해도 이 프로젝트를 마운트한다. 필요하면 `TEMPORAL_DOCKER_IMAGE` 환경변수로 이미지 이름을 바꿀 수 있다.

[구현·실행 안내](code/README.md): `00_changmin`은 유지하고, 01–07은 공통 `code/data` 입력·지원 여부를 확인한다. 실행 가능한 변형과 미지원·미구현 상태를 분리한다. [공통 입력 검증 결과](code/COMMON_INPUT_STATUS.md).

## FO 벤치마크 OPTIC 실행

[run/run_optic_fo.sh](run/run_optic_fo.sh) 맨 위의 변수만 수정한 뒤 실행한다.

```bash
./run/run_optic_fo.sh
```

현재 선택은 `02_butler_fo`의 `p3`, OPTIC 옵션 `-N`, CPU 최대 2개, 프로세스 가상 메모리 12GiB, 인스턴스당 경과시간·CPU 시간 300초다. `BENCHMARK="01_tomato_fo"`, `INSTANCES=("p1" "p2")`처럼 바꾸면 순서대로 실행한다. `INSTANCES=("all")`은 해당 도메인의 `instance/*.pddl` 전체를 실행한다. 여러 인스턴스를 병렬로 실행하지 않는다.

양팔 FO 도메인도 같은 실행기를 쓴다. `./run/run_optic_fo.sh 05_barman_fo all`, `./run/run_optic_fo.sh 06_cafe_fo all`로 각각 p1–p3를 실행한다. 인자를 생략하면 상단 설정을 사용한다. 행동·시간·필수 중첩은 각 도메인의 `temp_time.md`에 정리했다.

양팔의 완전관측 확률 전이 버전은 `07_barman_mdp`, `08_cafe_mdp`다. `./run/run_mdp_env.sh 08_cafe_mdp p1`은 C++ 환경 입력을 검사하고, `--replay <commands.json>`은 행동을 재생한다. 현재 새 두 도메인의 탐색 planner는 연결하지 않았다. [확률 효과와 지지 시작 규칙](docs/guideline/STOCHASTIC_FO_DUAL_ARM.md)을 확인한다.

양팔 PO 확장은 `09_barman_po`, `10_cafe_po`다. 병 잔량·냅킨 재고를 숨기고 검사·보충 행동을 제공한다. `./run/run_po_env.sh 09_barman_po p1`로 환경을 검사한다. 원본 POMCP에는 `random` rollout·`tree` 갱신으로 연결하며, 전체 계획 성공 실험은 아직 수행하지 않았다. [PO 모델·실행 설정](docs/guideline/PARTIALLY_OBSERVED_DUAL_ARM.md)을 따른다.

다른 디렉터리나 프로젝트 Docker 안에서도 호출할 수 있다. Python 3 표준 라이브러리로 planner 프로세스의 CPU affinity·가상 메모리·시간을 제한하며, Docker에서는 컨테이너 자원 한도도 함께 적용된다. 결과는 `code/results/optic_fo/`의 실행별 폴더에 `.log`·성공한 `.plan`·입력 해시와 상태를 담은 `summary.json`으로 저장한다. 종료 코드만으로 성공을 판정하지 않고 OPTIC의 `Solution Found` 출력도 확인한다. 이 스크립트는 계획 탐색과 기록을 수행하며 별도의 계획 유효성 검사기는 아니다.

[벤치마크 목록·PO 초안·승격 입력](code/data/benchmarks/README.md): 집사/토마토 FO, PO 설계 상태, 검증 명령과 원본 TP-MCTS 입력을 구분한다.

## 읽기 자료

두 FO 도메인의 C++ 온라인 실행은 `./run/run_tp_mcts_fo.sh`를 사용한다. 2026-11-10부터 GitHub 원본 기준의 start/end·STN·PTRPG·root-interval 코어가 기본이다. 기본값은 두 도메인의 p1–p5 순차 실행, CPU 2개·메모리 12GiB·탐색 1초·결정 응답 5초·인스턴스 실행 300초다. `./run/run_tp_mcts_fo.sh --benchmarks 02_butler_fo --instances p1`로 하나만 실행할 수 있다. 원본 가정대로 탐색 중 모델 시간은 정지한다. [원본 비교·지원 범위·빌드](code/01_TP_MCTS_CPP/README.md)를 확인한다. 이전 맞춤 UCT 결과는 새 기준 결과와 구분한다.

- [리뷰 읽기 안내](docs/review/01_읽기_안내.md): 번호순으로 정리한 한글 리뷰 문서와 그림·지도 안내.
- [Temporal Planning의 계보와 네 축](docs/review/03_시간_계획의_계보와_연구_지도.md): Action·Timeline·시간 네트워크의 연결부터 보기. [클릭형 지도](asset/review/html/temporal_research_map.html).
- [현재 문제 정의](docs/review/02_연구_문제와_환경_정의.md): 정해진 근무시간, 동적 업무·외생 이벤트, 확률적 실행시간과 관측.
- [직접 관련 문헌 비교](docs/literature/09_Bounded_Continual_Robot_Planning/REVIEW.md): 연구별 가정과 보장의 경계.
- [문헌 모음](docs/literature/README.md): 2026-10-26 기준 교재·강의·논문 75개 항목, 정식 PDF 72개.
- [읽는 순서](docs/literature/READING_GUIDE.md): 기초 → 온라인 실행 → 불확실성·부분 관측 → 멀티로봇.
- [출처·판본 목록](docs/literature/SOURCES.md): 제목, 저자, 연도와 원문 출처.
- [추가 교재·구현 링크](docs/literature/LINKS.md).
- [CSV](docs/literature/catalog.csv) · [BibLaTeX](docs/literature/references.bib).

처음에는 ICAPS 2020 Temporal Planning 강의(T03)와 *Automated Planning and Acting* 4장(T01)을 읽는다. 이후 STN, PDDL2.1, online execution을 공부하고, 부분 관측과 멀티로봇을 연결해 본다.

## 검토할 문제

1. 실제 시각, 지속 시간, deadline, 구간 조건, 동시성을 어떻게 표현할 것인가?
2. 실행 중 새로운 관측이 들어오면 plan·schedule·belief 중 무엇을 갱신할 것인가?
3. 동종·이종 로봇의 능력, 작업 분담, 도구·공간 자원을 어떻게 정의할 것인가?
4. 식재료의 상태처럼 관측 전에는 알 수 없는 정보를 어떻게 유지할 것인가?

가사 사례는 세탁 중 요리, 가열 중 감시, 정해진 하교 시각, 재료 부패 발견 후 작업 변경 등을 포함한다. 사람에게 묻는 질의는 현재 범위에서 제외하며, 로봇의 작업 중 지각·관측은 고려한다. 문제 정의와 관련 연구를 확인하면서 연구 범위를 구체화한다.

## 문헌 자료 보관

`docs/literature/`에 문헌 안내, 서지 기록, PDF 원본과 관리 도구를 함께 보관한다.
CSV·JSON과 BibLaTeX의 원문 경로는 이 폴더를 기준으로 한 상대경로다.
문서·서지·도구는 Git에서 관리하며, PDF는 `.gitignore`에 따라 로컬에 보관하고 별도로 백업한다.

**2026-10-20 추가:** U07(Mausam–Weld 2008)과 B05(Khonji–Khalifa 2023) 공식 PDF를 추가하여 현재 59개 항목·PDF 57개다. [부분 관측·시간·온라인 결정 연결](docs/review/05_부분_관측과_확률적_실행시간.md)을 함께 정리했다.

**2026-10-18 로컬 확인:** 57개 항목 중 PDF 55개를 확보했다. T08의 누락 파일을 복구했고, T07(Cushing 학위논문)과 Q07(goal anticipation 논문)은 미확보다. PDFKit 열기·쪽 수, 파일 형식·크기·SHA-256을 확인했다. T01의 과거 해시 불일치와 기존 비정식 파일의 중복 관계는 [점검 기록](docs/review/07_문헌_자료집_점검_기록.md)에 남겼다.

프로젝트 루트에서 실행한다.

```bash
# 재수집: Python 3, curl, 네트워크 필요
python3 tools/download_literature.py
# 특정 항목만 재시도
python3 tools/download_literature.py --only T07
# 현재 다운로드 기록으로 문서·CSV·BibLaTeX 재생성
python3 docs/literature/_tools/build_catalog.py
```

기존 PDF는 기본 형식을 확인한 뒤 건너뛴다. Poppler로 검증하는 별도 수집 도구는
`docs/literature/_tools/download.py`이며, `requests`, `pdfinfo`, `pdftotext`가 필요하다.

현재 파일의 확보 여부와 해시는 `docs/literature/_metadata/downloads.json`에서 확인한다.
초기 수집 기록은 `downloads_2026-10-12.json`, 다른 체크아웃의 2026-10-13 재수집 기록은
`downloads_2026-10-13.json`에 보존한다. 해당 체크아웃에서는 T08의 TLS 오류로 43개를 확보했으며,
당시 PDFKit 검사 결과는 `_metadata/pdf_validation.json`에 있다.
`catalog.csv`와 서지 문서는 현재 기록을 기준으로 재생성한다.
GitHub에서 로컬 PDF를 열 수 없을 때는 [SOURCES.md](docs/literature/SOURCES.md)의 원문 출처 URL을 사용한다. 현재 확인 결과는 `_metadata/targeted_review_validation_2026-10-18.json`에도 보관한다.
