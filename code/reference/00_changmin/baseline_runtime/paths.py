"""Legacy paper data and relocated observation fixtures for shared command-line entries."""
from pathlib import Path

CODE_ROOT = Path(__file__).resolve().parents[3]
DATA_ROOT = CODE_ROOT / 'data'
DEFAULT_INSTANCE = 'paper/03_hosting_1'


def bundle_paths(domain=None, problem=None, config=None, instance=None):
    explicit = [domain, problem, config]
    if instance is not None and any(explicit):
        raise ValueError('Use --instance OR --domain/--problem/--config')
    if any(explicit):
        if not all(explicit):
            raise ValueError('--domain, --problem, --config are required together')
        return tuple(Path(p).expanduser().resolve() for p in explicit)
    selected = Path(instance or DEFAULT_INSTANCE)
    # The retained sensing fixture moved out of code/data with the benchmarks.
    # Accept its new selector and its historical spelling, with the same
    # containment check; no arbitrary directory traversal is permitted.
    if selected.parts[:2] in (('benchmark', 'fixtures'), ('benchmarks', 'fixtures')):
        base = CODE_ROOT.parent / 'benchmark/fixtures'
        folder = (base / Path(*selected.parts[2:])).resolve()
    else:
        base = DATA_ROOT
        folder = (base / selected).resolve()
    if not folder.is_relative_to(base.resolve()):
        raise ValueError('--instance must select a directory inside code/data or benchmark/fixtures')
    paths = tuple(folder/name for name in ('domain.pddl','problem.pddl','config.json'))
    if not all(p.is_file() for p in paths):
        raise ValueError('Instance must contain domain.pddl, problem.pddl, config.json: ' + str(folder))
    return paths
