# TP-MCTS (Temporal Planning Monte Carlo Tree Search)

논문 원문: [TP_MCTS.pdf](TP_MCTS.pdf) · [7편 통합 리뷰](../../../asset/docs/03_review/10_온라인_계획_baseline_7편_통합_리뷰.md).

TP-MCTS algorithm combines the well-known Monte Carlo Tree Search (MCTS) algorithm (Coulom 2006) with ideas from classical temporal
planning. Specifically, the nodes of the tree developed by
TP-MCTS contains both a state and a Simple Temporal Network (STN) (Dechter, Meiri, and Pearl 1991), which represents the various temporal constraints the plan must satisfy
and comes with efficient consistency checking and solution generation algorithms.

## 공통 PDDL 입력

프로젝트 루트에서 `python3 code/reference/01_TP_MCTS/main.py --instance paper/03_hosting_1 --solve`를 실행하면 형제 폴더 `code/data`의 세 파일을 읽는다. `--instance`를 생략해도 같은 Hosting-1 입력을 사용한다. 이 진입점은 입력 로더만 `00_changmin`과 공유하고, compiler·MDP·STN·MCTS·온라인 실행은 이 폴더의 원본 `unified_planning`을 사용한다. 의존성·Docker를 포함한 다섯 구현 공통 실행법은 [상위 안내](../../README.md)에 있다. 기존 Python 도메인 실행법은 아래와 같다.

## domains

* **Stuck Car(C)** - C cars are stuck in the mud. The goal of the C agents is to get the cars out of the mud before a deadline is reached.
* **Hosting(H)** - Guests will arrive soon, necessitating a clean house and
prepared food prior to their arrival. H parameter defines the complexity of the domain. 
* **Nasa Rover(R)** - A probabilistic variant of the well-known NASA Rover domain from the 2002 AIPS Planning Competition (Long and Fox 2003a) with R different rovers.
* **Machine Shop(O)** - This domain captures a manufacturing environment comprising various subtasks, including shaping, painting, polishing, and more.
* **Simple-x** - In this simple domain, there are x distinct actions, each of which accomplishes a unique goal upon completion.
* **Conc** - This domain was designed to challenge the planners’ abilities to handle problems requiring maximal concurrency to meet a deadline.
* **Prob Conc+G** - A probabilistic version of the Conc domain.
* **Prob Match Cellar(x)** - A probabilistic version of the Match Cellar domain.

## Quick Start

### Docker

Run from this repository directory (`code/reference/01_TP_MCTS`). Docker must be installed
and running. The container uses Python 3.10 and the dependencies pinned in
`requirements-docker.txt`. It uses this repository's modified `unified_planning`
package. Compose mounts the repository at `/app`, so code edits and logs persist
on the host. The image supports Apple silicon and Intel without forcing an
emulated architecture.

```bash
bash docker-compose.sh build
bash docker-compose.sh run --rm tp-mcts bash runexp -l log/nasa_rover_docker.log run_domain.py --domain nasa_rover --deadline 35 --runs 3
cat log/nasa_rover_docker.log
```

To see each decision in the terminal, run the Python script directly:

```bash
bash docker-compose.sh run --rm tp-mcts python3 unified_planning/run_domain.py --domain nasa_rover --deadline 35 --runs 3
```

For the paper's root-interval setting, explicitly add
`--selection_type rootInterval --search_time 1 --search_depth 30`.
The original script defaults to `avg` selection and search depth 40.
`docker-compose.sh` uses `docker compose` when available, otherwise the Compose
binary bundled with Docker Desktop on macOS. System-wide CLI links are optional.
Its `build` command builds the single image directly with `docker build`, avoiding
a Compose Bake path-normalization issue with Korean folder names on macOS.

### Local Python

To Run an experiment use the bash file runexp:

```bash
$ cd code/reference/01_TP_MCTS
$ bash runexp -l log/nasa_rover.log run_domain.py --domain nasa_rover --deadline 35 --runs 3 
```

This command computes the TP-MCTS algorithm on the Nasa Rover(1) domain with a deadline of 35 seconds `N = 3` runs and outputs the results to nasa_rover.log file. 

For more usage parameters see "[usage parameters](doc/usage_parameters.txt)".

