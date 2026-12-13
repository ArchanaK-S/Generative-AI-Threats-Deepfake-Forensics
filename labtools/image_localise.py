#!/usr/bin/env python3
"""Student addition: where do reference/query differences occur? (Pillow only)"""
from PIL import Image, ImageChops
import argparse, json
from pathlib import Path
ap = argparse.ArgumentParser()
ap.add_argument('--reference',default='casefiles/image_reference.png')
ap.add_argument('--query', required=True)
ap.add_argument('--output', required=True)
a = ap.parse_args()
base = Image.open(a.reference).convert('RGB')
q = Image.open(a.query).convert('RGB')
if base.size != q.size:
   q = q.resize(base.size)
r, g, b = ImageChops.difference(base, q).split()
d = ImageChops.lighter(ImageChops.lighter(r, g), b)
total = base.size[0] * base.size[1]
res = {'query': a.query, 'image_size': list(base.size), 'thresholds': {}}
for t in (10, 30):
   mask = d.point(lambda v, t=t: 255 if v > t else 0)
   n = mask.histogram()[255]
   res['thresholds'][str(t)] = {
       'pixels_changed': n,
       'percent_of_image': round(100 * n / total,2),
       'bounding_box_left_top_right_bottom': list(mask.getbbox()) if n else None}
res['note'] = 'Spatial summary only; does not identify cause of AI generation.'
Path(a.output).parent.mkdir(parents=True, exist_ok=True)
Path(a.output).write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2))
