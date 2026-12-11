#!/usr/bin/env python3
"""Download public sources in sources.json; validate PDFs and record provenance.
Requires requests and Poppler pdfinfo/pdftotext. Never overwrites a valid PDF.
"""
import concurrent.futures, datetime, hashlib, json, os, re, subprocess
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin
import requests
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/'_metadata'
class Links(HTMLParser):
 def __init__(self): super().__init__(); self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='meta' and a.get('name','').lower()=='citation_pdf_url': self.links.insert(0,a.get('content',''))
  if tag=='a' and any(x in a.get('href','').lower() for x in ['.pdf','/download/']): self.links.append(a['href'])
def check(path):
 if not path.is_file() or b'%PDF-' not in path.read_bytes()[:1024]: raise ValueError('not a PDF')
 p=subprocess.run(['pdfinfo',str(path)],capture_output=True,text=True,timeout=30)
 if p.returncode: raise ValueError('pdfinfo rejected file')
 return int(re.search(r'^Pages:\s+(\d+)',p.stdout,re.M).group(1))
def fetch(item):
 path=(ROOT/item['path']).resolve()
 if not path.is_relative_to(ROOT): raise ValueError('path outside collection')
 path.parent.mkdir(parents=True,exist_ok=True)
 oldpath=META/'downloads.json'
 previous={x['id']:x for x in json.loads(oldpath.read_text())} if oldpath.exists() else {}
 record=dict(id=item['id'],path=item['path'],checked_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),attempts=[])
 try: pages=check(path); record.update(previous.get(item['id'],{})); record['status']='downloaded'
 except Exception:
  queue=list(item['pdf_urls']); seen=set()
  while queue:
   url=queue.pop(0)
   if url in seen: continue
   seen.add(url)
   part=path.with_suffix('.part')
   try:
    with requests.get(url,timeout=(15,60),stream=True,headers={'User-Agent':'AcademicReadingCollection/1.0'}) as r:
     r.raise_for_status()
     total=0
     with part.open('wb') as out:
      for chunk in r.iter_content(65536):
       total+=len(chunk)
       if total>160*1024*1024: raise ValueError('size limit exceeded')
       out.write(chunk)
     if b'%PDF-' not in part.read_bytes()[:1024]:
      parser=Links(); parser.feed(part.read_text(errors='replace')[:2000000])
      candidates=[urljoin(r.url,x) for x in parser.links]
      queue=candidates[:3]+queue
      raise ValueError('HTML response; followed PDF links' if candidates else 'non-PDF response')
     pages=check(part); os.replace(part,path)
     record.update(status='downloaded',download_url=url,resolved_url=r.url,content_type=r.headers.get('Content-Type',''))
     break
   except Exception as e:
    record['attempts'].append(dict(url=url,error=str(e)))
   finally:
    part.unlink(missing_ok=True)
  else:
   record['status']='unavailable'; print(item['id']+' UNAVAILABLE',flush=True); return record
 record.update(pages=pages,bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
 # Temporary excerpts are for local verification, not redistributed as another copy.
 excerpt=Path('/tmp/temporal_firstpages'); excerpt.mkdir(exist_ok=True)
 subprocess.run(['pdftotext','-f','1','-l','2',str(path),str(excerpt/(item['id']+'.txt'))],capture_output=True,timeout=30)
 print(f"{item['id']} OK {pages} pages",flush=True)
 return record
if __name__=='__main__':
 items=json.loads((META/'sources.json').read_text())
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  records=list(pool.map(fetch,items))
 (META/'downloads.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
 print('RESULT',len([x for x in records if x['status']=='downloaded']),'/',len(records),flush=True)
