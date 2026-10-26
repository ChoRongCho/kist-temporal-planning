"""Readable initial state and temporal constraints for the command-line output."""

from .constraints import create_init_stn


def describe(mdp):
    stn = create_init_stn(mdp)
    return {
        "name": mdp.problem.name,
        "events": len(mdp.problem.actions),
        "initial_true": sorted(map(str, mdp.initial_state().predicates)),
        "goals": sorted(map(str, mdp.problem.goals)),
        "deadline": mdp.deadline(),
        "initial_stn": str(stn),
    }
