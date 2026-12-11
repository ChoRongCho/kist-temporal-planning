#!/usr/bin/env python3
"""Collect public paper PDFs listed in ../_metadata/sources.json; verify and log."""
import argparse
import concurrent.futures
import datetime
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unicodedata
from urllib.parse import urljoin, urlparse

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / '_metadata'


def normalized(value):
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]', '', value)


def inspect_pdf(path, title, accepted_titles=None):
    data = path.read_bytes()
    if not data.startswith(b'%PDF-') or b'%%EOF' not in data[-16384:]:
        raise ValueError('Not a complete PDF')
    result = subprocess.run(['pdfinfo', str(path)], capture_output=True, text=True, timeout=15)
    pages = re.search(r'^Pages:\s+(\d+)', result.stdout, re.M)
    if result.returncode or not pages:
        raise ValueError('PDF parser could not read pages')
    text = subprocess.run(['pdftotext', '-f', '1', '-l', '3', str(path), '-'],
                          capture_output=True, text=True, timeout=20).stdout
    actual = normalized(text[:18000])
    titles = [title] + (accepted_titles or [])
    exact = any(normalized(t) in actual for t in titles)
    overlap = 0
    for t in titles:
        words = set(re.findall(r'[a-z]{4,}', unicodedata.normalize('NFKD', t).lower()))
        overlap = max(overlap, sum(normalized(w) in actual for w in words) / max(1, len(words)))
    if not exact and overlap < .85:
        raise ValueError(f'Paper title mismatch (word coverage {overlap:.2f})')
    return dict(bytes=len(data), pages=int(pages.group(1)), sha256=hashlib.sha256(data).hexdigest(),
                title_verified=True, title_verification='normalized substring' if exact else 'word coverage',
                title_word_coverage=round(overlap, 3))


def fetch(url, destination):
    # Only public scholarly URLs from the manifest/landing pages; no credentials.
    result = subprocess.run(
        ['curl', '--fail', '--location', '--silent', '--show-error',
         '--connect-timeout', '8', '--max-time', '40', '--max-filesize', '100000000',
         '--user-agent', 'Mozilla/5.0 (public scholarly paper collection)',
         '--output', str(destination), '--write-out', '%{url_effective}', url],
        capture_output=True, text=True, timeout=45)
    if result.returncode:
        raise ValueError((result.stderr.strip() or f'curl exit {result.returncode}')[-400:])
    return result.stdout.strip()


def discover(text, base_url):
    links = []
    # Scholar metadata reliably identifies full-text PDFs on OJS and repositories.
    for tag in re.findall(r'<meta\b[^>]+>', text, re.I):
        attrs = dict((a.lower(), html.unescape(b)) for a, _, b in
                     re.findall(r'([\w:-]+)\s*=\s*([\"\x27])(.*?)\2', tag, re.S))
        if attrs.get('name', '').lower() in ('citation_pdf_url', 'wkhealth_pdf_url'):
            links.append(urljoin(base_url, attrs.get('content', '')))
    for quote, href in re.findall(r'href\s*=\s*([\"\x27])(.*?)\1', text, re.I | re.S):
        href = html.unescape(href)
        if ('.pdf' in href.lower() or '/article/download/' in href or '/doi/pdf' in href
                or ('ora.ox.ac.uk' in base_url and '/files/' in href)):
            link = urljoin(base_url, href)
            if urlparse(link).scheme in ('http', 'https'):
                links.append(link)
    return list(dict.fromkeys(links))[:10]


def materialize(source, temporary, destination):
    if source.get('extract_pages'):
        start, end = source['extract_pages']
        with tempfile.TemporaryDirectory() as directory:
            template = str(Path(directory) / 'page-%03d.pdf')
            subprocess.run(['pdfseparate', '-f', str(start), '-l', str(end), str(temporary), template],
                           check=True, capture_output=True, timeout=30)
            parts = sorted(Path(directory).glob('page-*.pdf'))
            if len(parts) != end-start+1:
                raise ValueError('Wrong extracted page count')
            subprocess.run(['pdfunite', *map(str, parts), str(destination)],
                           check=True, capture_output=True, timeout=30)
    else:
        shutil.copy2(temporary, destination)


def download(source, extras):
    target = ROOT / source['path']
    target.parent.mkdir(parents=True, exist_ok=True)
    record = dict(id=source['id'], title=source['title'], path=source['path'],
                  checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat(), attempts=[])
    if source.get('version_note'):
        record['version_note'] = source['version_note']
    if target.exists():
        try:
            record.update(inspect_pdf(target, source['title'], source.get('accepted_titles')), status='available', acquisition='already_present')
            return record
        except ValueError as e:
            record['attempts'].append(dict(path=source['path'], error=str(e)))
    with tempfile.TemporaryDirectory(prefix='temporal-papers-') as directory:
        payload = Path(directory)/'response'
        candidate = Path(directory)/'validated.pdf'
        for local in source.get('local_sources', []):
            local_path = (ROOT/local).resolve()
            if not local_path.is_file():
                continue
            try:
                materialize(source, local_path, candidate)
                evidence = inspect_pdf(candidate, source['title'], source.get('accepted_titles'))
                shutil.copy2(candidate, target)
                record.update(evidence, status='available', acquisition='existing_local_copy',
                              source_path=local, source_sha256=hashlib.sha256(local_path.read_bytes()).hexdigest())
                if source.get('extract_pages'):
                    record['extracted_pdf_pages'] = source['extract_pages']
                return record
            except (ValueError, OSError, subprocess.SubprocessError) as e:
                record['attempts'].append(dict(path=local, error=str(e)))
        queue = list(dict.fromkeys(extras + source['pdf_urls'] + [source['landing_url']]))
        seen = set()
        while queue and len(seen) < 14:
            url = queue.pop(0).split('#')[0]
            if url in seen:
                continue
            seen.add(url)
            try:
                effective = fetch(url, payload)
                if payload.read_bytes().startswith(b'%PDF-'):
                    materialize(source, payload, candidate)
                    evidence = inspect_pdf(candidate, source['title'], source.get('accepted_titles'))
                    shutil.copy2(candidate, target)
                    record.update(evidence, status='available', acquisition='downloaded',
                                  download_url=url, resolved_url=effective)
                    if source.get('extract_pages'):
                        record['extracted_pdf_pages'] = source['extract_pages']
                    return record
                discovered = discover(payload.read_text(errors='replace'), effective)
                record['attempts'].append(dict(url=url, resolved_url=effective,
                                               result='HTML landing page', discovered_pdf_urls=discovered))
                queue = [u for u in discovered if u not in seen] + queue
            except (ValueError, OSError, subprocess.SubprocessError) as e:
                record['attempts'].append(dict(url=url, error=str(e)))
    record['status'] = 'unavailable'
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', nargs='+')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--extra-url', nargs=2, action='append', default=[], metavar=('ID', 'URL'))
    args = parser.parse_args()
    sources = json.loads((META/'sources.json').read_text())
    report = META/'downloads.json'
    records = {r['id']: r for r in json.loads(report.read_text())} if report.exists() else {}
    chosen = [s for s in sources if not args.only or s['id'] in args.only]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(download, s, [u for id, u in args.extra_url if id==s['id']]) for s in chosen]
        for future in concurrent.futures.as_completed(futures):
            r = future.result()
            previous = records.get(r['id'])
            if previous and r.get('acquisition')=='already_present':
                r = {**previous, **{k:v for k,v in r.items() if k not in ('acquisition','attempts')}}
            elif previous and previous.get('attempts'):
                r['previous_attempts'] = previous.get('previous_attempts', [])+previous['attempts']
            records[r['id']] = r
            temporary = report.with_suffix('.tmp')
            temporary.write_text(json.dumps([records[s['id']] for s in sources if s['id'] in records],
                                            ensure_ascii=False, indent=2)+'\n')
            temporary.replace(report)
            print(f"{r['id']}: {r['status']} ({r.get('pages',0)} pages, {r.get('bytes',0):,} bytes)", flush=True)
    print(f"Available: {sum(r['status']=='available' for r in records.values())}/{len(sources)}", flush=True)


if __name__ == '__main__':
    main()
