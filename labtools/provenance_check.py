#!/usr/bin/env python3
"""Compare evidence to ICDFA training manifest. NOT a C2PA signature verifier."""
import hashlib,json,argparse
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--manifest',default='casefiles/training_manifest.json');ap.add_argument('--directory',default='casefiles');ap.add_argument('--output',default='results/provenance_check.json');a=ap.parse_args()
items=json.loads(Path(a.manifest).read_text())['records'];out=[]
for x in items:
    path=Path(a.directory)/x['file'];actual=hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
    out.append({'file':x['file'],'match':actual==x['sha256'],'expected_sha256':x['sha256'],'actual_sha256':actual})
result={'checks':out,'pass':all(x['match'] for x in out),'limitations':'A local hash list validates only against its supplied reference. It does not authenticate publisher identity, prove origin, or validate C2PA signatures.'}
p=Path(a.output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(result,indent=2));print('Hash verification', 'PASSED' if result['pass'] else 'FAILED',len(out),'records')
