"""The 25 Table 1 instances; deadlines from the released runexpMain script."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from problem_io import up
import unified_planning.domains
from unified_planning.engines.compilers import Grounder


def row(slug, label, domain, objects, garbage, deadline, actions, propositions):
    return dict(id=slug, label=label, domain=domain, object_amount=objects,
                garbage_amount=garbage, deadline=deadline,
                paper_actions=actions, paper_propositions=propositions)


INSTANCES = [
    row("01_stuck_car_1", "Stuck Car(1)", "stuck_car_1o", 1, 0, 15, 7, 9),
    row("02_stuck_car_2", "Stuck Car(2)", "stuck_car", 2, 0, 20, 24, 18),
    row("03_hosting_1", "Hosting-1", "hosting", 1, 1, 10, 2, 3),
    *[row(f"{3+n:02d}_nasa_rover_{n}", f"Nasa Rover({n})", "nasa_rover", n, 0, 35, a, p)
      for n, a, p in [(1, 33, 27), (2, 66, 80), (3, 99, 159)]],
    *[row(f"{5+n:02d}_machine_shop_{n}", f"Machine Shop({n})", "machine_shop", n, 0, 27, a, p)
      for n, a, p in [(2, 30, 26), (3, 75, 45), (4, 148, 68)]],
    *[row(f"{i:02d}_simple_{n}", f"Simple-{n}", "simple", 1, n, 15, n, n)
      for i, n in enumerate([10, 11, 12, 13, 15], 10)],
    row("15_conc", "Conc", "conc", 1, 0, 15, 9, 9),
    *[row(f"{9+n:02d}_prob_conc_{n}", f"Prob Conc+{n}", "prob_conc", 1, n, 15, n+4, 5)
      for n in [7, 8, 9, 10]],
    row("20_hosting_2", "Hosting-2", "hosting", 1, 2, 10, 4, 4),
    *[row(f"{20+n:02d}_prob_match_cellar_{n}", f"P. Match Cell.({n})", "prob_match_cellar", n, 0, 10, n*(n+1), n*4)
      for n in range(1, 6)],
]

CLASSES = {
    "stuck_car_1o": up.domains.Stuck_Car_1o, "stuck_car": up.domains.Stuck_Car,
    "hosting": up.domains.Hosting, "nasa_rover": up.domains.Nasa_Rover,
    "machine_shop": up.domains.Machine_Shop, "simple": up.domains.Simple,
    "conc": up.domains.Conc, "prob_conc": up.domains.Prob_Conc,
    "prob_match_cellar": up.domains.Prob_MatchCellar,
}


def original_instance(entry):
    model = CLASSES[entry["domain"]](kind="regular", deadline=entry["deadline"],
        object_amount=entry["object_amount"], garbage_amount=entry["garbage_amount"])
    mapping = model.grounding_map() if entry["domain"] == "nasa_rover" else None
    grounded = Grounder(mapping)._compile(model.problem).problem
    return model, mapping, grounded
