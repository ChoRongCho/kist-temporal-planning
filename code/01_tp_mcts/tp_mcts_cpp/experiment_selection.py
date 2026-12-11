"""Resolve command-line experiment selections before starting TP-MCTS runs."""
import re
import secrets


from .leaf_evaluation import COMPONENTS

BASELINES = ("ptrpg", "temporal_landmark", "optic", "sapa_min_slack", "lpg_time_threats",
             "til_relaxed", "sapa_maxspan", "sapa_sumduration")
VARIANTS = tuple(COMPONENTS)
STANDARD_HEURISTICS = BASELINES + VARIANTS
PDDL_HEURISTICS = STANDARD_HEURISTICS + ("til_relaxed_mod",)
LEGACY_HEURISTICS = (
    "temporal_landmark", "optic", "sapa_min_slack", "lpg_time_threats", "til_relaxed",
    "sapa_maxspan", "sapa_sumspan", "window_work", "duration_work", "work_slack", "work_threats", "work_til",
)
HISTORICAL = ("ptrpg", *(f"legacy:{name}" for name in LEGACY_HEURISTICS))
MDP_HEURISTICS = PDDL_HEURISTICS + HISTORICAL[1:] + ("legacy:sapa_deadline_minus_slack",)
REGISTERED = {"mdp": PDDL_HEURISTICS, "pddl": PDDL_HEURISTICS}
PAPER = dict.fromkeys(REGISTERED, BASELINES)


def add_selection_arguments(parser, *, heuristic, seed):
    parser.add_argument("--heuristic", "--heuristics", dest="heuristics", nargs="+", default=[heuristic],
                        help="휴리스틱 이름 목록 또는 all, paper, variants, legacy(MDP).")
    parser.add_argument("--seed", "--seeds", dest="seeds", nargs="+", default=[str(seed)],
                        help="정수, 양 끝을 포함하는 범위 또는 random. 예: 1 3 5-10")


def selected_heuristics(parser, stage, requested):
    available = REGISTERED[stage]
    if "all" in requested:
        if len(requested) != 1:
            parser.error("휴리스틱 all은 단독으로 지정하세요.")
        return list(STANDARD_HEURISTICS)
    result = []
    for name in requested:
        if name == "paper":
            result.extend(PAPER[stage])
        elif name == "variants":
            result.extend(VARIANTS)
        elif name == "legacy" and stage == "mdp":
            result.extend(HISTORICAL)
        elif name in available or (stage == "mdp" and name in MDP_HEURISTICS):
            result.append(name)
        else:
            parser.error(f"{stage}에서 지원하지 않는 휴리스틱 {name!r}. --list에서 이름과 지원 범위를 확인하세요.")
    if len(result) != len(set(result)):
        parser.error("선택한 휴리스틱이 중복됩니다.")
    return result


def selected_seeds(parser, requested):
    seeds = []
    for token in requested:
        if token == "random":
            seeds.append(None)
            continue
        match = re.fullmatch(r"([0-9]+)(?:-([0-9]+))?", token)
        if not match:
            parser.error(f"잘못된 seed {token!r}. 0 이상의 정수, 1-10 같은 범위 또는 random을 사용하세요.")
        start = int(match[1])
        end = int(match[2]) if match[2] else start
        if not start <= end < 2**64:
            parser.error(f"seed 범위 {token!r}는 0 ≤ 시작 ≤ 끝 < 2^64여야 합니다.")
        seeds.extend(range(start, end + 1))

    # Reserve explicit seeds first so a random draw cannot duplicate a later entry.
    used = {s for s in seeds if s is not None}
    if len(used) + seeds.count(None) != len(seeds):
        parser.error("지정한 seed가 중복됩니다. 겹치는 범위나 정수를 확인하세요.")
    for index, seed in enumerate(seeds):
        if seed is None:
            draw = secrets.randbits(64)
            while draw in used:
                draw = secrets.randbits(64)
            seeds[index] = draw
            used.add(draw)
    return seeds
