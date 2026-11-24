"""Offline deterministic planning, fully observed MDPs, and POMDP inputs."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
BENCHMARK_ROOT = ROOT / 'benchmark'
DOMAINS = ('tomato', 'butler', 'barman', 'cafe', 'machine_shop', 'prob_match_cellar')
PO_BENCHMARKS = tuple(name + '_po' for name in DOMAINS)
FO_BENCHMARKS = tuple(name + '_fo' for name in DOMAINS)
MDP_BENCHMARKS = FO_BENCHMARKS
POMDP_BENCHMARKS = PO_BENCHMARKS
PAPER_FO_BENCHMARKS = FO_BENCHMARKS[4:]
OFFLINE_BENCHMARKS = tuple(f'01_offline/{i:02d}_{name}' for i,name in enumerate(DOMAINS,1))
REFERENCE_BENCHMARKS = ('reference/07_barman_mdp', 'reference/08_cafe_mdp')
BENCHMARK_FOLDERS = {
    **{name+'_fo': f'02_mdp/{i:02d}_{name}' for i,name in enumerate(DOMAINS,1)},
    **{name+'_po': f'03_pomdp/{i:02d}_{name}' for i,name in enumerate(DOMAINS,1)},
}
# Retain logical identities and past CLI selections, without duplicate files.
LEGACY_LEVELS = {'01_offline':'offline','02_mdp':'mdp','03_pomdp':'pomdp'}
ALIASES = {folder:name for name,folder in BENCHMARK_FOLDERS.items()}
ALIASES.update({f'{i:02d}_{name}_fo': name+'_fo' for i,name in enumerate(DOMAINS,1)})
ALIASES.update({f'{i+6:02d}_{name}_po': name+'_po' for i,name in enumerate(DOMAINS,1)})
ALIASES.update(dict(zip(('03_tomato_po','04_butler_po','09_barman_po','10_cafe_po'),PO_BENCHMARKS)))
ALIASES.update(dict(zip(('05_tomato_po','06_butler_po','07_barman_po','08_cafe_po',
                         '09_machine_shop_po','10_prob_match_cellar_po'),PO_BENCHMARKS)))
ALIASES.update(dict(zip(('reference/01_tomato_fo','reference/02_butler_fo',
                         'reference/05_barman_fo','reference/06_cafe_fo'),OFFLINE_BENCHMARKS[:4])))
ALIASES.update({'05_barman_fo':'01_offline/03_barman','06_cafe_fo':'01_offline/04_cafe',
                '07_barman_mdp':'reference/07_barman_mdp','08_cafe_mdp':'reference/08_cafe_mdp'})

ALIASES.update({folder.replace('02_mdp/','mdp/').replace('03_pomdp/','pomdp/'):name for name,folder in BENCHMARK_FOLDERS.items()})
ALIASES.update({name.replace('01_offline/','offline/'):name for name in OFFLINE_BENCHMARKS})


def canonical_name(name):
    value = ALIASES.get(name,name)
    if value not in PO_BENCHMARKS + FO_BENCHMARKS + OFFLINE_BENCHMARKS + REFERENCE_BENCHMARKS:
        raise ValueError(f'Unknown benchmark: {name}')
    return value


def benchmark_directory(name):
    name = canonical_name(name)
    return BENCHMARK_ROOT / BENCHMARK_FOLDERS.get(name,name)


def benchmark_inputs(name,instance):
    name = canonical_name(name)
    folder = benchmark_directory(name)
    if not re.fullmatch(r'p[1-9][0-9]*',instance):
        raise ValueError(f'Instance must be p1, p2, ...: {instance}')
    extension = 'pddl' if name in OFFLINE_BENCHMARKS + PAPER_FO_BENCHMARKS else 'yaml'
    paths = (folder/f'domain.{extension}',folder/'instance'/f'{instance}.{extension}')
    if any(not p.is_file() for p in paths):
        raise ValueError(f'Missing benchmark inputs: {name}/{instance}')
    return paths


def instance_names(name):
    folder = benchmark_directory(name)/'instance'
    return sorted((p.stem for p in folder.iterdir()
                   if p.is_file() and re.fullmatch(r'p[1-9][0-9]*',p.stem)),key=lambda n:int(n[1:]))
