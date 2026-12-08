"""Export upstream FO bundles and the Machine Shop resource correction."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

from .pddl_adapter import sexpr, typed
from .paper_fo_input import source_paths

ROOT = Path(__file__).resolve().parents[3]
FAMILIES = {
    '02_mdp/05_machine_shop': ('07_machine_shop_2', '08_machine_shop_3', '09_machine_shop_4'),
    '02_mdp/06_prob_match_cellar': tuple(f'{20+i:02d}_prob_match_cellar_{i}' for i in range(1, 6)),
}
MACHINE_OPERATIONS = frozenset(('polish', 'spraypaint', 'immersionpaint', 'lathe', 'grind'))


def machine_shop_domain(source):
    """Reserve a machine from the start of machining through its completion."""
    source = source.replace('    (free ?m - type-machine)',
                            '    (free ?m - type-machine)\n    (operation-idle ?m - type-machine)')
    for operation in MACHINE_OPERATIONS:
        start = source.index(f'  (:durative-action {operation}\n')
        end = source.find('\n  (:durative-action ', start+1)
        action = source[start:end]
        action = action.replace(':condition (and', ':condition (and (at start (operation-idle ?machine))')
        action = action.replace(':effect (and',
                                ':effect (and (at start (not (operation-idle ?machine)))'
                                ' (at end (operation-idle ?machine))')
        source = source[:start] + action + source[end:]
    return source


def machine_shop_problem(path):
    objects = next(section[1:] for section in sexpr(path)[2:] if section[0] == ':objects')
    idle = ''.join(f'(operation-idle {name}) ' for name, kind in typed(objects) if kind == 'type-machine')
    return path.read_text().replace('(:init ', '(:init ' + idle, 1)


def export_sources():
    for folder, sources in FAMILIES.items():
        destination = ROOT / 'benchmark' / folder
        (destination / 'instance').mkdir(parents=True, exist_ok=True)
        rows = []
        machine_shop = folder.endswith('/05_machine_shop')
        for index, source_name in enumerate(sources, 1):
            source = ROOT / 'code/data/paper' / source_name
            domain = (source / 'domain.pddl').read_text()
            problem = (source / 'problem.pddl').read_text()
            if machine_shop:
                domain = machine_shop_domain(domain)
                problem = machine_shop_problem(source / 'problem.pddl')
            target = destination / 'domain.pddl'
            if index > 1 and target.read_text() != domain:
                raise ValueError(f'Family domains differ: {source_name}')
            target.write_text(domain)
            (destination / 'instance' / f'p{index}.pddl').write_text(problem)
            shutil.copyfile(source / 'config.json', destination / 'instance' / f'p{index}.config.json')
            rows.append(dict(instance=f'p{index}', paper_bundle=source_name,
                source_sha256={name: hashlib.sha256((source/name).read_bytes()).hexdigest()
                               for name in ('domain.pddl', 'problem.pddl', 'config.json')}))
        (destination / 'provenance.json').write_text(json.dumps(dict(
            source_commit='b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239',
            observability='full', transformation=(
                'add one operation-idle fact per machine; mutually exclude machining at the same machine'
                if machine_shop else 'byte-for-byte copies; layout only'),
            instances=rows), indent=2)+'\n')
        print(f'{folder}: {len(rows)} bundles')


def export_native_inputs():
    from .bundle_adapter import Bundle
    from .cpp_backend import export_model
    from .model_compiler import load_model_compiler

    _, convert = load_model_compiler()
    for folder, sources in FAMILIES.items():
        for i in range(1, len(sources) + 1):
            paths = source_paths(ROOT / 'benchmark' / folder, f'p{i}')
            bundle = Bundle(*paths)
            compiled = convert(bundle.to_tp_mcts()).converted_problem
            model = {
                'source_sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                  for path in paths},
                'ground_actions': len(bundle.actions),
                'actions': [action.name for action in compiled.actions],
                'task_deadline': bundle.config['deadline'],
                'original_experiment': bundle.config.get('experiment', {}),
                'payload': export_model(compiled),
            }
            destination = paths[1].with_suffix('.native.json')
            destination.write_text(json.dumps(model, indent=2) + '\n', encoding='utf-8')
            print(destination.relative_to(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--native-only', action='store_true')
    if parser.parse_args().native_only:
        export_native_inputs()
    else:
        export_sources()


if __name__ == '__main__':
    main()
