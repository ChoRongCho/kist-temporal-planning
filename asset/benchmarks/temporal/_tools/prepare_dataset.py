#!/usr/bin/env python3
"""Extract IPC durative-action variants and build explicit task manifests."""
import argparse
import csv
import hashlib
import io
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path, PurePosixPath
import re
import stat
from zipfile import ZIP_DEFLATED, ZipFile
from zoneinfo import ZoneInfo


def digest(data):
    return hashlib.sha256(data).hexdigest()


def text(data):
    return re.sub(r';[^\n]*', '', data.decode('utf-8', errors='replace')).lower()


def csv_bytes(rows, fields):
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode('utf-8')


def short_name(variant):
    """Keep variant distinctions while shortening repeated IPC qualifiers."""
    replacements = [
        ('road-traffic-accident-management', 'road-traffic'),
        ('temporal-machine-shop', 'machine-shop'),
        ('temporal-satisficing', ''),
        ('numeric-fluents', 'numeric'),
        ('timed-initial-literals', 'til'),
        ('time-windows', 'windows'),
        ('time-simple', 'simple'),
        ('hand-coded', 'hand'),
        ('automatic', 'auto'),
        ('no-tankage', 'no-tanks'),
        ('tankage', 'tanks'),
        ('preferences', 'pref'),
        ('constraints', 'constr'),
        ('compiled', 'comp'),
    ]
    result = variant
    for original, abbreviated in replacements:
        result = result.replace(original, abbreviated)
    result = re.sub(r'(^|-)temporal(?=-|$)', r'\1', result)
    return re.sub('-+', '-', result).strip('-')


def indexed_names(keys):
    """Restart two-digit alphabetical indexing inside each IPC year."""
    counts = defaultdict(int)
    result = {}
    for year, variant in sorted(keys):
        counts[year] += 1
        result[(year, variant)] = f'{counts[year]:02d}_{short_name(variant)}'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', required=True, type=Path)
    parser.add_argument('--destination', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    target = args.destination
    if any(target.glob('ipc-*')) or (target / 'tasks.csv').exists():
        raise SystemExit('Existing dataset found; use a fresh destination to avoid overwriting data.')

    with ZipFile(args.archive) as source:
        bad = source.testzip()
        if bad:
            raise SystemExit('ZIP CRC failure: ' + bad)
        commit = source.comment.decode('ascii')
        groups = defaultdict(list)
        metadata = {}
        infos = source.infolist()
        roots = {PurePosixPath(i.filename).parts[0] for i in infos}
        if len(roots) != 1:
            raise SystemExit('Expected a single source root.')
        source_root = next(iter(roots))
        for info in infos:
            path = PurePosixPath(info.filename)
            if path.is_absolute() or '..' in path.parts:
                raise SystemExit('Unsafe archive path: ' + info.filename)
            if stat.S_ISLNK(info.external_attr >> 16):
                raise SystemExit('Unexpected source symlink: ' + info.filename)
            if len(path.parts) >= 5 and path.parts[2] == 'domains' and not info.is_dir():
                key = (path.parts[1], path.parts[3])
                groups[key].append(info)
                # Inspect domain files, excluding problem instances.
                if path.suffix == '.pddl' and path.parts[4] != 'instances':
                    body = text(source.read(info))
                    count = len(re.findall(r'\(\s*:durative-action\b', body))
                    if count:
                        requirements = re.search(r'\(:requirements\b([^)]*)\)', body)
                        name = re.search(r'\(\s*define\s*\(\s*domain\s+([^\s()]+)', body)
                        if not name:
                            raise SystemExit('Missing domain identifier: ' + info.filename)
                        metadata[info.filename] = {
                            'durative_actions': count,
                            'requirements': ' '.join(requirements.group(1).split()) if requirements else '',
                            'name': name.group(1),
                        }
        selected = {key: values for key, values in groups.items()
                    if any(i.filename in metadata for i in values)}
        if not selected:
            raise SystemExit('No durative-action variants found.')
        names = indexed_names(selected)
        name_rows = [
            {'year': int(year.removeprefix('ipc-')), 'index': benchmark.split('_', 1)[0],
             'original_name': variant, 'benchmark': benchmark,
             'directory': f'{year}/{benchmark}', 'original_directory': f'{year}/{variant}'}
            for (year, variant), benchmark in names.items()
        ]
        content = {}
        tasks = []
        domains = []
        for (year, variant), values in sorted(selected.items()):
            benchmark = names[(year, variant)]
            base = f'{source_root}/{year}/domains/{variant}/'
            files = {i.filename[len(base):]: i for i in values}
            for relative, info in files.items():
                content[f'{year}/{benchmark}/{relative}'] = source.read(info)
            instances = sorted((name for name in files if name.startswith('instances/') and name.endswith('.pddl')),
                               key=lambda name: (int(re.search(r'(\d+)\.pddl$', name).group(1)), name))
            if not instances:
                raise SystemExit('No instances in ' + variant)
            used_domains = set()
            domain_requirements = set()
            for problem in instances:
                number = re.search(r'(\d+)\.pddl$', problem).group(1)
                domain = 'domain.pddl' if 'domain.pddl' in files else f'domains/domain-{number}.pddl'
                if domain not in files or files[domain].filename not in metadata:
                    raise SystemExit(f'Missing durative domain for {year}/{variant}/{problem}')
                info = metadata[files[domain].filename]
                problem_body = text(content[f'{year}/{benchmark}/{problem}'])
                problem_domain = re.search(r'\(:domain\s+([^\s()]+)', problem_body)
                if not problem_domain or problem_domain.group(1) != info['name']:
                    raise SystemExit(f'Domain identifier mismatch: {year}/{variant}/{problem}')
                problem_name = re.search(r'\(\s*define\s*\(\s*problem\s+([^\s()]+)', problem_body)
                if not problem_name:
                    raise SystemExit('Missing problem identifier: ' + problem)
                prefix = f'{year}/{benchmark}'
                domain_data = content[f'{prefix}/{domain}']
                problem_data = content[f'{prefix}/{problem}']
                tasks.append({
                    'task_id': f'{year}/{variant}/instance-{number}',
                    'year': int(year.removeprefix('ipc-')),
                    'variant': variant,
                    'benchmark': benchmark,
                    'domain': f'{prefix}/{domain}',
                    'problem': f'{prefix}/{problem}',
                    'domain_name': info['name'],
                    'problem_name': problem_name.group(1),
                    'durative_actions': info['durative_actions'],
                    'requirements': info['requirements'],
                    'domain_sha256': digest(domain_data),
                    'problem_sha256': digest(problem_data),
                })
                used_domains.add(domain)
                domain_requirements.add(info['requirements'])
            domains.append({
                'year': int(year.removeprefix('ipc-')), 'variant': variant, 'benchmark': benchmark,
                'directory': f'{year}/{benchmark}', 'instances': len(instances),
                'domain_files': len(used_domains),
                'domain_layout': 'shared' if used_domains == {'domain.pddl'} else 'per-instance',
                'requirements': ' | '.join(sorted(domain_requirements)),
            })

        task_fields = list(tasks[0])
        baseline = [row for row in tasks if row['year'] in {2011, 2014}]
        unique = []
        seen = set()
        for row in sorted(baseline, key=lambda row: -row['year']):
            pair = row['domain_sha256'], row['problem_sha256']
            if pair not in seen:
                unique.append(row)
                seen.add(pair)
        unique.sort(key=lambda row: (row['year'], row['variant'], int(row['task_id'].rsplit('-', 1)[1])))
        starter_names = {'match-cellar', 'floor-tile', 'temporal-machine-shop', 'driver-log', 'road-traffic-accident-management'}
        starter = [row for row in baseline if row['year'] == 2014 and row['variant'].removesuffix('-temporal-satisficing') in starter_names]
        manifests = {
            'benchmark_names.csv': csv_bytes(name_rows, list(name_rows[0])),
            'tasks.csv': csv_bytes(tasks, task_fields),
            'domains.csv': csv_bytes(domains, list(domains[0])),
            'suites/baseline.csv': csv_bytes(baseline, task_fields),
            'suites/baseline_unique.csv': csv_bytes(unique, task_fields),
            'suites/starter.csv': csv_bytes(starter, task_fields),
        }
        for year in sorted({row['year'] for row in tasks}):
            manifests[f'suites/ipc-{year}.csv'] = csv_bytes([row for row in tasks if row['year'] == year], task_fields)
        # Keep the upstream README and any root-level licence/notice files.
        for info in infos:
            parts = PurePosixPath(info.filename).parts
            if len(parts) == 2 and not info.is_dir() and re.match(r'(README|LICENSE|LICENCE|COPYING|NOTICE)', parts[1], re.I):
                content[f'source/{parts[1]}'] = source.read(info)

        target.mkdir(parents=True, exist_ok=True)
        for relative, data in {**content, **manifests}.items():
            path = target / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        archive_path = target / 'archives/ipc-temporal-selected.zip'
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(archive_path, 'w', ZIP_DEFLATED) as selected_zip:
            for relative, data in sorted(content.items()):
                selected_zip.writestr(relative, data)
            selected_zip.writestr('benchmark_names.csv', manifests['benchmark_names.csv'])
        for relative, expected in {**content, **manifests}.items():
            if (target / relative).read_bytes() != expected:
                raise SystemExit('Extraction mismatch: ' + relative)
        with ZipFile(archive_path) as selected_zip:
            if selected_zip.testzip():
                raise SystemExit('Selected ZIP CRC failure')
            for relative, expected in content.items():
                if selected_zip.read(relative) != expected:
                    raise SystemExit('Selected ZIP mismatch: ' + relative)
            if selected_zip.read('benchmark_names.csv') != manifests['benchmark_names.csv']:
                raise SystemExit('Selected ZIP name mapping mismatch')
        summary = {
            'downloaded_on': datetime.now(ZoneInfo('Asia/Seoul')).date().isoformat(),
            'repository': 'https://github.com/potassco/pddl-instances',
            'download_url': 'https://codeload.github.com/potassco/pddl-instances/zip/refs/heads/master',
            'commit': commit,
            'upstream_archive_sha256': digest(args.archive.read_bytes()),
            'upstream_archive_bytes': args.archive.stat().st_size,
            'selection': 'All variants whose domain PDDL contains an uncommented :durative-action; original files retained byte-for-byte with indexed short directory names.',
            'directory_naming': {'format': 'NN_short-name', 'index_scope': 'per IPC year, sorted by original variant name', 'mapping': 'benchmark_names.csv', 'original_variant_and_task_ids': 'preserved'},
            'selected_archive': str(archive_path.relative_to(target)),
            'selected_archive_sha256': digest(archive_path.read_bytes()),
            'selected_archive_bytes': archive_path.stat().st_size,
            'variants': len(domains), 'tasks': len(tasks),
            'by_year': {str(year): {'variants': sum(d['year'] == year for d in domains), 'tasks': sum(t['year'] == year for t in tasks)} for year in sorted({t['year'] for t in tasks})},
            'suites': {'baseline': len(baseline), 'baseline_unique': len(unique), 'starter': len(starter)},
            'deduplication': 'baseline_unique removes only byte-identical domain/problem SHA-256 pairs, preferring the newer IPC year; semantic duplicates may remain.',
            'validation': {'source_zip_crc': 'passed', 'selected_zip_crc': 'passed', 'original_file_bytes': 'matched', 'task_paths': 'all exist', 'domain_problem_identifiers': 'matched', 'durative_action_in_every_task_domain': True, 'planner_execution': 'not run', 'pddl_semantic_validation': 'not run'},
        }
        (target / 'download_manifest.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
        print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
