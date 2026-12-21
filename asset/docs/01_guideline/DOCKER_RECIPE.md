# 프로젝트 공통 Docker 레시피

작성: 2026-11-04. `02_KIST_TEMPORAL` 프로젝트에서 Docker 환경을 구성하며 변경한 파일, 실제로 만난 오류와 최종 사용법을 모았다. Docker Engine 자체를 설치한 기록은 아니며, 이미 설치된 Docker 위에 프로젝트 실행 환경을 만든 기록이다.

## 1. 완성된 구성

**프로젝트 하나에 공통 이미지 하나를 사용한다.** Baseline마다 이미지를 따로 만들지 않는다.

| 항목 | 최종 설정 |
|---|---|
| 이미지 | `kist-temporal:local` |
| 기반 이미지 | `python:3.10-slim-bookworm` |
| 컨테이너 사용자 | `KIST-temporalPlanning` |
| 컨테이너 호스트명 | `KIST-temporalPlanning` |
| 사용자 UID/GID | 빌드를 호출한 호스트 사용자의 UID/GID |
| 컨테이너 홈 | `/home/KIST-temporalPlanning` |
| 프로젝트 위치 | `/workspace` — 호스트 프로젝트 전체를 읽기·쓰기 bind mount |
| 기본 명령 | Bash |
| CPU 한도 | 컨테이너 전체 2코어 상당 (`--cpus 2`), 특정 코어 고정은 아님 |
| 메모리 한도 | 컨테이너 전체 12GiB (`--memory 12g`) |
| 추가 swap | 없음 (`--memory-swap 12g`, 메모리 한도와 동일) |
| 프롬프트 | `KIST-temporalPlanning@KIST-temporalPlanning:/workspace$` |
| 색상 | 프롬프트의 색상 코드 제거, `ls`·`grep` 색상 해제, `NO_COLOR=1`, `CLICOLOR=0` |
| 빌드 시점 | 이미지가 없을 때 또는 `--rebuild` 지정 시 |
| 종료 | `exit` 시 컨테이너 제거, 이미지와 프로젝트 파일은 유지 |

색상 해제는 터미널의 기본 글자색을 사용한다는 의미다. 모든 프로그램이 `NO_COLOR`를 준수하는 것은 아니므로, 명시적으로 색상을 출력하는 개별 프로그램까지 강제로 제거하지는 않는다.

## 2. 준비할 파일

프로젝트 루트에 다음 네 파일을 추가했고, 사용법을 루트 README에 반영했다.

| 파일 | 역할 |
|---|---|
| [Dockerfile](../../../Dockerfile) | Python 환경, 프로젝트 사용자, 홈·프롬프트·색상 설정 |
| [requirements.txt](../../../requirements.txt) | 공통 Python 의존성 진입점 |
| [.dockerignore](../../../.dockerignore) | 빌드에 필요한 파일만 Docker build context에 포함 |
| [run_docker.sh](../../../run_docker.sh) | 권한 검사, 필요 시 빌드, 프로젝트 마운트, Bash 또는 지정 명령 실행 |
| [README.md](../../../README.md) | 공통 환경 사용법 안내 |

기존 baseline별 Dockerfile과 실행 도우미는 남아 있지만, 이 공통 환경을 사용할 때는 호출하지 않는다. 연구노트 `20261104.md`는 별도의 연구 정리이며 Docker 실행 설정 파일이 아니다.

### Python 의존성

루트 `requirements.txt`에서 기존 `code/00_changmin/requirements.txt`를 참조한다.

```text
dill==0.3.8
networkx==2.8.8
numpy==1.26.4
```

PO 벤치마크 YAML 입력을 위해 `PyYAML>=6,<7`, 문헌 수집용 Python 도구를 위해 `requests>=2.32,<3`도 포함한다. 수정된 Unified Planning은 저장소에 포함된 버전을 사용하므로 PyPI의 `unified-planning`을 별도로 설치하지 않는다.

현재 Python baseline에 필요한 패키지를 공통으로 제공한다. MRTA의 현재 Python 구현은 MATLAB·Octave가 필요하지 않다. 별도 원본 MATLAB 실행 환경, LaTeX 조판 환경은 포함하지 않는다. Git·curl·Poppler를 요구하는 문헌 관리 작업은 도구가 설치된 호스트에서 실행한다.

### Build context와 실제 프로젝트 파일

`.dockerignore`는 기본적으로 모든 파일을 제외하고 Dockerfile·두 requirements 파일 및 그 부모 디렉터리만 허용한다. 따라서 코드·데이터·PDF·Git 이력·로컬 설정을 이미지에 복사하지 않는다.

실행할 때는 프로젝트 전체를 `/workspace`에 마운트한다. 빌드에서 제외한 파일도 호스트 프로젝트에 있으면 컨테이너에서 접근할 수 있다. `.dockerignore`는 실행 시 마운트에 대한 접근 제한이 아니다.

## 3. 처음 들어가기

호스트 터미널에서 실행한다.

```bash
cd ~/Project/02_KIST_TEMPORAL
./run_docker.sh
```

스크립트가 수행하는 순서는 다음과 같다.

1. Docker CLI가 설치되어 있는지 확인한다.
2. `docker info`로 daemon 접근을 확인한다.
3. `permission denied`이면 `sudo docker`로 재시도한다. 필요하면 호스트 사용자 비밀번호를 입력한다.
4. `kist-temporal:local` 이미지가 없으면 빌드한다.
5. 프로젝트 전체를 `/workspace`에 연결한다.
6. 원래 호스트 사용자의 UID/GID로 Bash에 진입한다.

`sudo`는 호스트의 Docker 명령에 적용한다. 파일 소유권을 맞추기 위해 컨테이너 실행 UID/GID는 원래 사용자를 유지한다. 스크립트 전체를 `sudo ./run_docker.sh`로 실행하는 방식은 사용하지 않는다.

실행 권한이 없는 다른 체크아웃에서 사용할 경우 한 번 설정한다.

```bash
chmod +x run_docker.sh
```

정상 진입 예시:

```text
KIST-temporalPlanning@KIST-temporalPlanning:/workspace$
```

## 4. 평소 사용하기

이미지가 있으면 빌드하지 않고 바로 들어간다.

```bash
./run_docker.sh
```

컨테이너에서 프로젝트 루트를 기준으로 실행한다.

```bash
# TP-MCTS 모듈 구현 실행
python3 code/00_changmin/main.py --instance paper/03_hosting_1 --solve

# 공통 입력 지원 여부 확인
python3 code/compare_baselines.py --check-input

# 공통 입력으로 baseline 비교
python3 code/compare_baselines.py --instance paper/03_hosting_1 --search-time 1

# 테스트
python3 -m unittest discover -s code/tests -v
```

공통 입력을 읽는다는 사실과 모든 baseline이 모든 입력을 지원한다는 것은 다르다. 각 방법의 `unsupported`·`unimplemented` 상태는 [코드 설명](../../../code/README.md)을 따른다.

호스트에서 명령 하나만 실행한 후 종료할 수도 있다.

```bash
./run_docker.sh python3 code/compare_baselines.py --check-input
./run_docker.sh python3 -m unittest discover -s code/05_MRTA/tests -v
```

종료:

```bash
exit
```

프로젝트 안의 코드·문서 수정과 로그·결과는 호스트에 남는다. `/workspace` 밖의 컨테이너 파일, 홈에 임시로 저장한 파일, 컨테이너에서만 추가한 패키지는 종료 후 유지되지 않는다. 영구 의존성은 requirements 또는 Dockerfile에 기록하고 재빌드한다.

## 5. 변경 후 재빌드하기

| 바꾼 내용 | 필요한 작업 |
|---|---|
| Python 코드·PDDL·JSON·문서 | 재빌드 없이 바로 사용 |
| `run_docker.sh`의 실행 옵션 | 컨테이너를 나와 다시 실행 |
| Dockerfile·requirements·사용자·홈·프롬프트 설정 | `--rebuild` |
| 다른 UID/GID의 호스트 사용자로 실행 | 해당 사용자로 `--rebuild` |

```bash
./run_docker.sh --rebuild
```

재빌드해도 바뀌지 않은 레이어는 캐시를 사용한다. 재빌드 후 명령 하나를 실행할 수도 있다.

```bash
./run_docker.sh --rebuild python3 -m unittest discover -s code/tests -v
```

이미지 이름을 바꿀 경우:

```bash
TEMPORAL_DOCKER_IMAGE=kist-temporal:experiment ./run_docker.sh
```

### 자원 제한과 현재 실행에 적용하기

기본 실행은 컨테이너 전체에 `--cpus 2 --memory 12g --memory-swap 12g`를 적용한다. CPU는 2코어 상당의 사용량 한도이며 특정 두 코어에 고정하는 설정이 아니다. 메모리와 memory-swap을 같은 값으로 지정해 컨테이너의 추가 swap 사용을 막는다. [Docker 공식 자원 제한 설명](https://docs.docker.com/engine/containers/resource_constraints/)

메모리 한도를 넘으면 컨테이너 안의 프로세스가 OOM 종료될 수 있다. 제한은 해당 컨테이너의 모든 실행을 합친 값이며 여러 컨테이너는 각자 한도를 갖는다. 이 설정은 탐색 프로세스의 메모리 증가를 호스트 전체로 확장하지 않도록 제한하기 위한 것이다.

설정은 스크립트의 실행 옵션이므로 **재빌드는 필요 없다.** 기존 컨테이너를 나와 다시 `./run_docker.sh`를 실행하면 적용된다. 기본값을 바꾸려면 호스트에서 다음처럼 실행한다.

```bash
TEMPORAL_DOCKER_CPUS=1 ./run_docker.sh
TEMPORAL_DOCKER_CPUS=2 TEMPORAL_DOCKER_MEMORY=12g ./run_docker.sh
```

이미 탐색 중이라 종료하지 않고 제한을 걸려면 **다른 호스트 터미널**에서 대상 컨테이너 ID를 확인한 뒤 지정한다.

```bash
sudo docker ps --filter ancestor=kist-temporal:local
# 아래 컨테이너_ID를 위 출력의 실제 ID로 교체
sudo docker update --cpus 2 --memory 12g --memory-swap 12g 컨테이너_ID
sudo docker inspect --format 'CPU={{.HostConfig.NanoCpus}} Memory={{.HostConfig.Memory}} MemorySwap={{.HostConfig.MemorySwap}}' 컨테이너_ID
```

기본 설정의 inspect 값은 CPU `2000000000`, Memory와 MemorySwap 각각 `12884901888`이다. 현재 사용량이 새 한도를 이미 넘었다면 제한 변경 시 탐색이 종료될 수 있다. 실행 중인 컨테이너의 자원 변경은 [Docker update](https://docs.docker.com/reference/cli/docker/container/update/)를 사용한다.

```bash
sudo docker stats
```

스크립트를 거치지 않고 호스트에서 직접 실행한 OPTIC에는 컨테이너 제한이 적용되지 않는다. 컨테이너 안에서 planner를 실행해야 한다.

## 6. 실제로 만난 오류와 수정 레시피

### 6.1. Docker 소켓 접근 권한 오류

**증상**

```text
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

사용자의 호스트에서 `docker info`는 실패하고 `sudo docker info`는 성공했다. 따라서 daemon은 정상 실행 중이었고 일반 사용자의 접근 권한이 문제였다.

**적용한 수정:** `run_docker.sh`가 권한 오류일 때만 `sudo docker`로 재시도하도록 변경했다. 다른 연결 오류에서는 실제 오류 메시지를 출력하고 종료한다.

현재 스크립트를 사용하면 별도 그룹 변경 없이 sudo를 통해 실행할 수 있다. 스크립트가 호스트 계정의 그룹이나 Docker 소켓 권한을 변경한 것은 아니다.

### 6.2. APT의 `NOSPLIT` 오류

**증상**

```text
Clearsigned file isn't valid, got 'NOSPLIT'
```

초기 Dockerfile은 `apt-get update` 후 Bash·Git·curl·Poppler 등을 설치했다. Debian HTTP 저장소에서 정상 서명 메타데이터를 받지 못해 실패했다. 당시 로그만으로 네트워크 장비·프록시·서버 중 정확한 원인을 확정하지는 못했다.

**처음 시도:** Debian 저장소 주소를 HTTP에서 HTTPS로 바꾸고 재시도 횟수를 설정했다.

**결과:** 다음 TLS 오류가 발생하여 해결되지 않았다.

```text
Could not handshake: An unexpected TLS packet was received.
```

패키지 목록을 받지 못한 뒤 `Unable to locate package git/curl/poppler-utils`가 이어졌다. Git 설치 프로그램 자체의 오류가 아니라 저장소 통신 실패의 후속 증상이었다.

**최종 적용:** 현재 Python baseline 실행에 추가 Debian 패키지가 필요하지 않아 **APT 설치 단계 전체를 제거했다.** HTTPS 변경·재시도 설정도 해당 단계와 함께 제거했다. Python 의존성은 pip로 설치한다. 서명 또는 TLS 검증을 비활성화하는 우회는 적용하지 않았다.

이 변경은 기본 이미지의 APT 접근 의존성을 제거한 것이며, 호스트의 Debian 저장소 네트워크 문제가 해결됐다는 의미는 아니다. 이후 사용자가 제공한 로그에서 pip 설치와 이미지 빌드 완료를 확인했다.

### 6.3. `I have no name!` 프롬프트

**원인:** 호스트 UID/GID로 컨테이너를 실행했지만 해당 UID에 대응하는 사용자 계정이 이미지 안에 없었다.

**적용한 수정:** 빌드 인자 `HOST_UID`·`HOST_GID`를 전달해 `KIST-temporalPlanning` 계정과 그룹·홈을 생성했다. 컨테이너 호스트명도 같은 이름으로 설정했다. 단순히 프롬프트 문자열만 덮는 대신 사용자 계정을 추가했다.

```text
KIST-temporalPlanning@KIST-temporalPlanning:/workspace$
```

### 6.4. 프롬프트와 파일 목록 색상

**요구:** 호스트와 구분할 때 혼동되지 않도록 색상을 제거한다.

**적용한 수정:** 컨테이너 사용자의 `.bashrc` 끝에 색상 코드 없는 `PS1`과 `ls`·`grep` 계열의 `--color=never` alias를 추가했다. `LS_COLORS`를 해제하고 `NO_COLOR=1`, `CLICOLOR=0`을 설정했다. 글자색은 터미널 기본색을 사용한다.

이미 실행 중인 컨테이너는 이전 이미지 설정을 사용하므로, Dockerfile 변경 후에는 나와서 `./run_docker.sh --rebuild`로 들어간다.

### 6.5. 실행할 때마다 보이던 빌드 로그

**원인:** 초기 스크립트는 매번 `docker build`를 호출했다. 대부분 `CACHED`였으므로 패키지를 매번 새로 설치한 것은 아니지만 빌드 절차와 로그는 반복됐다.

**적용한 수정:** 먼저 이미지 존재 여부를 확인하고, 이미지가 없거나 `--rebuild`가 지정된 경우에만 빌드한다.

```bash
./run_docker.sh            # 기존 이미지로 진입
./run_docker.sh --rebuild  # 이미지 갱신 후 진입
```

### 6.6. C++ 실행 시 `GLIBC_2.38 not found`

2026-11-09, 호스트에서 빌드한 TP-MCTS C++ 실행 파일이 Debian bookworm 컨테이너의 glibc와 맞지 않아 첫 결정 전에 종료됐다. 모든 인스턴스의 `execution_error`, 결정 0회는 이 공통 바이너리 시작 실패였다.

**적용한 수정:** Zig로 정적 musl 바이너리를 빌드해 `code/01_tp_mcts/build/portable/tp_mcts`에 두고 온라인 실행기가 우선 선택하도록 변경했다. 배치 시작 전에 실행 파일의 온라인 프로토콜을 검사하며, 호환성 오류는 실험 전에 한 번 출력한다. Docker 이미지 재빌드나 시스템 glibc 교체는 필요 없다.

```bash
# 호환 바이너리가 이미 있으면 현재 컨테이너에서 바로 실행
./run/run_mdp.sh --benchmarks 01_tomato_fo --instances p1

# 새 체크아웃 또는 C++ 소스 변경 후: 빌드 도구를 한 번 설치하고 빌드
python3 -m pip install --target asset/cache/tp_mcts_cpp/build-tools \
  -r code/01_tp_mcts/requirements-build.txt
./code/01_tp_mcts/tools/build/build_tp_mcts_cpp.sh
```

빌드 도구와 바이너리는 프로젝트 마운트 안에 있으므로 컨테이너 종료 뒤에도 남는다. 같은 Linux CPU 아키텍처의 호스트·Docker에서 사용할 수 있다. 실제 프로젝트 이미지 안에서 검사 17개와 토마토 p1 전체 실행·계획 재생 검사를 통과했다. [실행·빌드 안내](../../../code/01_tp_mcts/README.md).

### 6.7. POMCP 실행 시 PyYAML 누락

`PyYAML이 필요합니다` 또는 `No module named yaml`이 나오면 실행 중인 Python에 YAML 파서가 없는 것이다. 현재 루트 requirements에는 `PyYAML>=6,<7`이 포함되어 있다. 프로젝트 소스가 bind mount로 갱신되어도 예전에 만든 이미지의 Python 패키지는 자동 갱신되지 않는다.

현재 컨테이너를 종료한 뒤 호스트 프로젝트 루트에서 이미지를 갱신한다.

```bash
exit
./run_docker.sh --rebuild
```

새 컨테이너에서 확인하고 실행한다.

```bash
python3 -c 'import yaml; print(yaml.__version__)'
./run/run_pomdp.sh tomato_po p1 --seed random
```

별도 virtualenv나 `PYTHON` override를 사용한다면 그 interpreter에도 PyYAML이 필요하다. `PYTHON` 환경변수로 지정한 Python은 이미지의 기본 Python과 다른 환경일 수 있다.

## 7. 여러 프로젝트와 함께 사용하기

Docker는 여러 컨테이너를 동시에 실행할 수 있다. 이 프로젝트와 `03_KIST_AgentTAMP`는 별도 이미지·프로젝트 디렉터리를 사용한다. 이 문서의 변경 대상은 `02_KIST_TEMPORAL`이다.

공통 환경 안에서는 `compare_baselines.py --docker`나 baseline별 Docker 도우미를 쓰지 않고 Python 진입점을 직접 실행한다. 컨테이너에 Docker 소켓을 마운트하지 않는다.

여러 컨테이너는 호스트 CPU·메모리를 공유하므로, 결정당 5초 등 계산시간을 측정하는 연구 실험에서는 다른 실행 부하를 통제하고 기록한다.

## 8. 확인된 상태

- 사용자 호스트의 로그에서 pip 설치, 이미지 빌드, `KIST-temporalPlanning` 계정으로 Bash 진입을 확인했다.
- 스크립트 문법과 diff 공백 검사를 수행했다.
- 모의 Docker 명령으로 정상 접근·sudo fallback·daemon 실패, 기존 이미지 재사용·최초 빌드·명시적 재빌드, 명령 인자 전달과 마운트 설정을 확인했다.
- 에이전트 세션에서는 Docker daemon 접근이 불가능해 실제 컨테이너 기반 baseline 테스트를 직접 완료하지 못했다. 컨테이너 진입 성공과 baseline 전체 검증 완료는 구분한다.

## 9. 자주 쓰는 명령 세 개

```bash
./run_docker.sh            # 들어가기
exit                      # 나오기
./run_docker.sh --rebuild  # 환경 설정·패키지를 바꿨을 때 갱신
```

## 2026-11-20 폴더 정리 후 경로

기존 `code/00_changmin`은 `code/reference/00_changmin`으로 이동했다. 루트 requirements·Dockerfile COPY·dockerignore 부모 허용 경로도 함께 갱신했다. PO 실행 입력은 루트 `benchmark/`, 공통 명령은 `./run/run_pomdp.sh`다. 이미 설치된 의존성은 같고, 코드·입력은 bind mount이므로 이번 경로 정리만으로 기존 Docker 이미지를 다시 빌드할 필요는 없다. 새 빌드에서는 새 requirements 경로를 사용한다.
