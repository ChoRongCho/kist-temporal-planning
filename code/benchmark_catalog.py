"""Canonical locations for active PO benchmarks and retained reference inputs."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
BENCHMARK_ROOT = ROOT / 'benchmark'
PO_BENCHMARKS = ('tomato_po', 'butler_po', 'barman_po', 'cafe_po')
ALIASES = dict(zip(('03_tomato_po', '04_butler_po', '09_barman_po', '10_cafe_po'), PO_BENCHMARKS))
REFERENCE_BENCHMARKS = (
    '01_tomato_fo', '02_butler_fo', '05_barman_fo', '06_cafe_fo',
    '07_barman_mdp', '08_cafe_mdp',
)


def canonical_name(name):
    value = ALIASES.get(name, name)
    if value not in PO_BENCHMARKS + REFERENCE_BENCHMARKS:
        raise ValueError(f'Unknown benchmark: {name}')
    return value


def benchmark_directory(name):
    name = canonical_name(name)
    return BENCHMARK_ROOT / name if name in PO_BENCHMARKS else BENCHMARK_ROOT / 'reference' / name


def benchmark_inputs(name, instance):
    folder = benchmark_directory(name)
    if not re.fullmatch(r'p[1-9][0-9]*', instance):
        raise ValueError(f'Instance must be p1, p2, ...: {instance}')
    extension = 'pddl' if name in REFERENCE_BENCHMARKS[:4] else 'yaml'
    paths = (folder / f'domain.{extension}', folder / 'instance' / f'{instance}.{extension}')
    if any(not p.is_file() for p in paths):
        raise ValueError(f'Missing benchmark inputs: {name}/{instance}')
    return paths


def instance_names(name):
    folder = benchmark_directory(name) / 'instance'
    return sorted((p.stem for p in folder.iterdir()
                   if p.is_file() and re.fullmatch(r'p[1-9][0-9]*', p.stem)), key=lambda n: int(n[1:]))
