"""One data root and instance selector shared by all five command-line entries."""
from pathlib import Path

CODE_ROOT = Path(__file__).resolve().parents[2]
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
    folder = (DATA_ROOT / (instance or DEFAULT_INSTANCE)).resolve()
    if not folder.is_relative_to(DATA_ROOT.resolve()):
        raise ValueError('--instance must select a directory inside code/data')
    paths = tuple(folder/name for name in ('domain.pddl','problem.pddl','config.json'))
    if not all(p.is_file() for p in paths):
        raise ValueError('Instance must contain domain.pddl, problem.pddl, config.json: ' + str(folder))
    return paths
