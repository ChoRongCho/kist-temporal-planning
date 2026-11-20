"""Combine the public three-file input; standalone JSON is a test fixture format."""

from .config import InputError, keys, read_json
from .builder import build_problem
from .pddl import pddl_spec

def load_pddl(domain_path, problem_path, deadline):
    """Internal deterministic fixture loader, used by differential tests."""
    return build_problem(pddl_spec(domain_path, problem_path, deadline))

def load_bundle(domain_path, problem_path, config_path):
    """Build one problem from domain.pddl + problem.pddl + config.json.

    Version 1 end_outcomes replaces complete deterministic END effects.
    Version 2 probabilistic_effects preserves deterministic effects and adds
    independent state-conditional groups, including instantaneous actions.
    Action keys refer to grounded action names (e.g. work_a).
    """
    config = read_json(config_path)
    keys(config, {"format", "deadline", "actions", "groundings", "symbols", "experiment"}, {"format", "deadline"})
    if config["format"] not in {"tp-mcts-extensions-1", "tp-mcts-extensions-2"}:
        raise InputError("Unsupported extensions format")
    if config["format"] == "tp-mcts-extensions-1" and ("groundings" in config or "symbols" in config):
        raise InputError("groundings and symbols require extensions-2")
    spec = pddl_spec(domain_path, problem_path, config["deadline"], config.get("groundings"))
    overrides = config.get("actions", {})
    if not isinstance(overrides, dict):
        raise InputError("Config actions must be an object keyed by grounded action name")
    actions = {action["name"]: action for action in spec["actions"]}
    unknown = set(overrides) - set(actions)
    if unknown:
        raise InputError(f"Config references unknown actions: {sorted(unknown)}")
    for name, extension in overrides.items():
        action = actions[name]
        if config["format"] == "tp-mcts-extensions-1":
            keys(extension, {"end_outcomes"}, {"end_outcomes"})
            action["effects"]["end"] = []
            action["outcomes"] = extension["end_outcomes"]
        else:
            keys(extension, {"probabilistic_effects"}, {"probabilistic_effects"})
            action["probabilistic_effects"] = extension["probabilistic_effects"]
    return build_problem(spec)


def load_json(path):
    return build_problem(read_json(path))
