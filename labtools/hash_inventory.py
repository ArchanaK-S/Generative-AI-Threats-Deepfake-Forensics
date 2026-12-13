#!/usr/bin/env python3
"""Record stable SHA-256 evidence inventory (read-only)."""
from pathlib import Path
import hashlib,csv,argparse
ap=argparse.ArgumentParser(); ap.add_argument('--input',default='casefiles'); ap.add_argument('--output',default='results/hash_inventory.csv'); a=ap.parse_args()
root=Path(a.input);out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
rows=[]
for p in sorted(root.rglob('*')):
    if p.is_file() and p.name!='training_manifest.json':
        rows.append([p.relative_to(root).as_posix(),hashlib.sha256(p.read_bytes()).hexdigest(),p.stat().st_size])
with out.open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['relative_path','sha256','bytes']);w.writerows(rows)
print('Evidence inventory:',out,'files:',len(rows))
