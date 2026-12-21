#!/usr/bin/env python3
"""Download the public PDFs in the literature catalog; keep local evidence."""
import argparse
import concurrent.futures
import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
LITERATURE = ROOT / 'asset/docs/02_literature'
SOURCES = LITERATURE / '_metadata/sources.json'
HISTORY = LITERATURE / '_metadata/downloads_2026-10-12.json'


def inspect_pdf(path):
    data = path.read_bytes()
    if not data.startswith(b'%PDF-') or b'%%EOF' not in data[-8192:]:
        raise ValueError('Response is not a complete PDF')
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', nargs='*', help='Download only these catalog IDs')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--extra-url', nargs=2, action='append', default=[], metavar=('ID', 'URL'))
    args = parser.parse_args()
    sources = json.loads(SOURCES.read_text())
    history = {x['id']: x for x in json.loads(HISTORY.read_text())}
    destination = LITERATURE
    metadata = destination / '_metadata'
    metadata.mkdir(parents=True, exist_ok=True)
    report_path = metadata / 'downloads.json'
    records = {x['id']: x for x in json.loads(report_path.read_text())} if report_path.exists() else {}

    def download(source):
        target = destination / source['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        record = {'id': source['id'], 'title': source['title'], 'path': source['path'],
                  'checked_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  'attempts': []}
        if target.exists():
            try:
                evidence = inspect_pdf(target)
                return {**records.get(source['id'], record), **evidence, 'status': 'downloaded'}
            except ValueError:
                pass
        prior = history.get(source['id'], {})
        extra_urls = [url for identifier, url in args.extra_url if identifier == source['id']]
        urls = list(dict.fromkeys(extra_urls + [prior.get('download_url')] + source['pdf_urls']))
        for url in filter(None, urls):
            with tempfile.NamedTemporaryFile(dir=target.parent, suffix='.part') as temporary:
                command = ['curl', '--fail', '--location', '--silent', '--show-error',
                           '--connect-timeout', '12', '--max-time', '90',
                           '--output', temporary.name, '--write-out', '%{url_effective}', url]
                try:
                    result = subprocess.run(command, capture_output=True, text=True, timeout=100)
                    if result.returncode == 35:
                        # Python uses a different TLS stack on some macOS installations.
                        with urllib.request.urlopen(url, timeout=90) as response:
                            Path(temporary.name).write_bytes(response.read())
                            result = subprocess.CompletedProcess(command, 0, response.url, '')
                    if result.returncode:
                        raise ValueError(result.stderr.strip() or f'curl exit {result.returncode}')
                    evidence = inspect_pdf(Path(temporary.name))
                    target.write_bytes(Path(temporary.name).read_bytes())
                    matches = evidence['sha256'] == prior.get('sha256')
                    record.update(evidence, status='downloaded', download_url=url,
                                  resolved_url=result.stdout.strip(), matches_previous_sha256=matches)
                    if matches and prior.get('pages'):
                        record['pages'] = prior['pages']
                    return record
                except (ValueError, OSError, subprocess.TimeoutExpired) as error:
                    record['attempts'].append({'url': url, 'error': str(error)})
        record['status'] = 'failed'
        return record

    selected = [s for s in sources if not args.only or s['id'] in args.only]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(download, source): source for source in selected}
        for future in concurrent.futures.as_completed(futures):
            record = future.result()
            records[record['id']] = record
            ordered = [records[s['id']] for s in sources if s['id'] in records]
            report_path.write_text(json.dumps(ordered, ensure_ascii=False, indent=2) + '\n')
            print(f"{record['id']}: {record['status']} ({record.get('bytes', 0):,} bytes)", flush=True)
    ok = sum(r['status'] == 'downloaded' for r in records.values())
    print(f'{ok}/{len(sources)} PDFs available in {destination}', flush=True)


if __name__ == '__main__':
    main()
