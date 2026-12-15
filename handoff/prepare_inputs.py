#!/usr/bin/env python3
"""Verify exact handoff archives and extract into isolated reference folders."""
import argparse, hashlib, json, pathlib, zipfile, shutil, stat
ROOT=pathlib.Path(__file__).resolve().parent

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def main():
    items=json.loads((ROOT/'INPUTS.json').read_text())['archives']
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--verify-only',action='store_true')
    ap.add_argument('--select',nargs='+',choices=[i['id'] for i in items],help='Select only these archives')
    args=ap.parse_args()
    for i in items:
        if args.select and i['id'] not in args.select: continue
        p=ROOT/i['file']
        if not p.is_file() or sha(p)!=i['sha256']: raise SystemExit(f'Input missing or hash mismatch: {p}')
        print(f"PASS {i['id']}: SHA256 {i['sha256']}")
        if args.verify_only: continue
        target=(ROOT/i['extract_to']).resolve()
        if not target.is_relative_to(ROOT): raise SystemExit('Unsafe extraction target')
        with zipfile.ZipFile(p) as z:
            for info in z.infolist():
                dest=(target/info.filename).resolve()
                if not dest.is_relative_to(target) or stat.S_ISLNK(info.external_attr>>16): raise SystemExit(f'Unsafe archive member {info.filename}')
                if dest.exists() and not info.is_dir():
                    # Never overwrite a modified reference file.
                    with z.open(info) as source, dest.open('rb') as existing:
                        while True:
                            a=source.read(1024*1024); b=existing.read(1024*1024)
                            if a!=b: raise SystemExit(f'Reference differs; preserve and move aside before extracting: {dest}')
                            if not a: break
            target.mkdir(parents=True,exist_ok=True)
            for info in z.infolist():
                dest=target/info.filename
                if info.is_dir(): dest.mkdir(parents=True,exist_ok=True); continue
                if dest.exists(): continue
                dest.parent.mkdir(parents=True,exist_ok=True)
                with z.open(info) as src,dest.open('xb') as out: shutil.copyfileobj(src,out)
                if (info.external_attr>>16)&stat.S_IXUSR: dest.chmod(dest.stat().st_mode|stat.S_IXUSR)
        print(f'Extracted {i["id"]} to {target}')
    print('Reference preparation complete. No Git working tree modified.')
if __name__=='__main__':main()
