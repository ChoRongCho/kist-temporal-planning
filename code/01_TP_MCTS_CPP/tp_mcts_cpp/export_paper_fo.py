"""Copy preserved upstream FO bundles without changing their model bytes."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[3]
FAMILIES = {
    '02_mdp/05_machine_shop': ('07_machine_shop_2', '08_machine_shop_3', '09_machine_shop_4'),
    '02_mdp/06_prob_match_cellar': tuple(f'{20+i:02d}_prob_match_cellar_{i}' for i in range(1, 6)),
}


def main():
    for folder, sources in FAMILIES.items():
        destination = ROOT / 'benchmark' / folder
        (destination / 'instance').mkdir(parents=True, exist_ok=True)
        rows = []
        for index, source_name in enumerate(sources, 1):
            source = ROOT / 'code/data/paper' / source_name
            domain = (source / 'domain.pddl').read_bytes()
            target = destination / 'domain.pddl'
            if index > 1 and target.read_bytes() != domain:
                raise ValueError(f'Family domains differ: {source_name}')
            shutil.copyfile(source / 'domain.pddl', target)
            shutil.copyfile(source / 'problem.pddl', destination / 'instance' / f'p{index}.pddl')
            shutil.copyfile(source / 'config.json', destination / 'instance' / f'p{index}.config.json')
            rows.append(dict(instance=f'p{index}', paper_bundle=source_name,
                source_sha256={name: hashlib.sha256((source/name).read_bytes()).hexdigest()
                               for name in ('domain.pddl', 'problem.pddl', 'config.json')}))
        (destination / 'provenance.json').write_text(json.dumps(dict(
            source_commit='b47cf68e2bc1a4ca5a2761f985a9fbfe3630f239',
            observability='full', transformation='byte-for-byte copies; layout only',
            instances=rows), indent=2)+'\n')
        print(f'{folder}: {len(rows)} unchanged original bundles')


if __name__ == '__main__':
    main()
