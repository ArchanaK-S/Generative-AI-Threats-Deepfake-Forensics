#!/usr/bin/env python3
"""Evaluate teaching-only scores for EDIT detection, not real deepfake AI detectors."""
import csv,argparse,json
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--input',default='casefiles/synthetic_detector_scores.csv');ap.add_argument('--threshold',type=float,default=.5);ap.add_argument('--output',default='results/validation_metrics.json');a=ap.parse_args()
rows=list(csv.DictReader(open(a.input,encoding='utf-8')))
tp=fp=tn=fn=0
for row in rows:
    truth=int(row['edited_ground_truth']);pred=int(float(row['simulated_detector_score'])>=a.threshold)
    if truth and pred:tp+=1
    elif not truth and pred:fp+=1
    elif truth and not pred:fn+=1
    else:tn+=1
out={'threshold':a.threshold,'sample_count':len(rows),'true_positive':tp,'false_positive':fp,'true_negative':tn,'false_negative':fn,'precision':round(tp/(tp+fp),4) if tp+fp else None,'recall':round(tp/(tp+fn),4) if tp+fn else None,'false_positive_rate':round(fp/(fp+tn),4) if fp+tn else None,'accuracy':round((tp+tn)/len(rows),4),'caveat':'These are instructor-authored synthetic scores for EDIT classification, NOT a functioning deepfake detection model.'}
p=Path(a.output);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
