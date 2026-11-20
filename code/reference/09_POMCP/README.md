# POMCP — pomdp-py 원본

[h2r/pomdp-py](https://github.com/h2r/pomdp-py)의 Git 추적 파일 전체를 `upstream/`에 가져왔다. GitHub 별은 조회일인 2026-11-17 기준 283개다. Python/Cython으로 작성된 POMDP 라이브러리이며, 그 안의 일반 POMCP 구현을 사용하기 위한 출발점이다.

Silver·Veness 논문 저자가 배포한 코드가 아니라 **해당 논문에 따른 공개 구현**이다. 라이선스는 [MIT](upstream/LICENSE)다.

C++ 이식은 [09_POMCP_cpp](../../09_POMCP_cpp/README.md)에 별도로 두며, 이 폴더의 원본은 변경하지 않는다.

## 가져온 버전

- 커밋: [`bd0e4392247aebfe9a95b449275237dcc25e7737`](https://github.com/h2r/pomdp-py/commit/bd0e4392247aebfe9a95b449275237dcc25e7737)
- 패키지 버전: `1.3.5.1`
- 원본 소스 수정: 없음. 중첩 Git 저장소 대신 추적 파일의 스냅샷을 보관한다.
- 출처·파일별 SHA-256·검증 범위: [UPSTREAM.json](UPSTREAM.json)

## 먼저 볼 파일

| 파일 | 역할 |
|---|---|
| [pomcp.pyx](upstream/pomdp_py/algorithms/pomcp.pyx) | Particle belief, 관측 후 트리 재사용, belief 갱신 |
| [po_uct.pyx](upstream/pomdp_py/algorithms/po_uct.pyx) | UCT 선택, 생성 모델 시뮬레이션, rollout, 가치 역전파 |
| [basics.pyx](upstream/pomdp_py/framework/basics.pyx) | State·Action·Observation, 전이·관측·보상 모델 인터페이스 |
| [particles.pyx](upstream/pomdp_py/representations/belief/particles.pyx) | Particle belief 갱신과 보충 |
| [tiger_problem.py](upstream/pomdp_py/problems/tiger/tiger_problem.py) | Tiger 모델과 계획·관측·belief 갱신 예제 |

탐색은 현재 belief에서 상태를 표본 추출하고, 행동·관측 이력 트리에 시뮬레이션을 누적한다. 실제 행동과 관측을 받은 뒤 해당 가지를 새 루트로 사용한다. 이 구현은 탐색 중 다음 관측 노드에 particle을 모으며, 선택된 가지의 particle을 보충해 다음 belief를 만든다. 시뮬레이션에서 만나지 못한 관측은 원본의 `Particle deprivation` 예외로 처리한다.

## 설치와 현재 확인 범위

프로젝트 루트에서, 사용할 Python 환경의 pip로 로컬 소스를 설치할 수 있다.

```bash
python3 -m pip install ./code/reference/09_POMCP/upstream
```

원본 빌드에는 C 컴파일러와 setuptools·wheel·Cython이 필요하다. Python 의존성은 원본 [pyproject.toml](upstream/pyproject.toml)에 정의되어 있다. 이번에는 프로젝트 공통 Docker나 requirements를 변경하지 않았다.

가져온 모든 파일을 해당 커밋의 Git 객체와 대조했다. 패키지 설치·컴파일 및 실행 검증은 아직 수행하지 않았다.

현재 `03_tomato_po`·`04_butler_po`의 YAML을 읽는 어댑터는 없다. 다음 연결 작업은 YAML 로더와 생성 모델, 초기 belief 표본 추출, 실행·관측 루프다. Duration·진행 중 행동·병행 실행·시간 제약을 상태와 전이에 반영하는 작업도 필요하다. 일반 POMCP 소스를 가져온 것과 우리 temporal benchmark를 실행할 수 있는 것은 구분한다.
