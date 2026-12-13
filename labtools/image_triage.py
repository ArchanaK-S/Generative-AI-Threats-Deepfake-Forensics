#!/usr/bin/env python3
"""AIMS: compare a known-reference image and training query; not a deepfake detector."""
from PIL import Image,ImageChops,ImageEnhance,ImageStat
from pathlib import Path
import argparse,hashlib,json,io
ap=argparse.ArgumentParser();ap.add_argument('--reference',default='casefiles/image_reference.png');ap.add_argument('--query',default='casefiles/image_edited.png');ap.add_argument('--output',default='results/image'); a=ap.parse_args()
out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
base=Image.open(a.reference).convert('RGB');query=Image.open(a.query).convert('RGB')
if base.size !=query.size: query=query.resize(base.size)
diff=ImageChops.difference(base,query)
ImageEnhance.Contrast(diff).enhance(4).save(out/'reference_difference.png')
stat=ImageStat.Stat(diff)
mean_abs=sum(stat.mean)/3
# ELA: exploratory compression visual only; cannot establish AI generation
buffer=io.BytesIO();query.save(buffer,format='JPEG',quality=85);buffer.seek(0)
rec=Image.open(buffer).convert('RGB')
ela=ImageEnhance.Contrast(ImageChops.difference(query,rec)).enhance(15)
ela.save(out/'compression_residual_illustration.png')
metrics={'reference':a.reference,'query':a.query,'mean_absolute_pixel_difference_0_255':round(mean_abs,4),'reference_sha256':hashlib.sha256(Path(a.reference).read_bytes()).hexdigest(),'query_sha256':hashlib.sha256(Path(a.query).read_bytes()).hexdigest(),'caveat':'Reference comparison and compression residuals detect differences, not deepfakes or AI generation.'}
(out/'image_metrics.json').write_text(json.dumps(metrics,indent=2))
print(json.dumps(metrics,indent=2))
