#!/usr/bin/env python3
"""Inspect WAV frame-level differences in synthetic signals; not a voice-clone detector."""
import wave,struct,argparse,json,math
from pathlib import Path
ap=argparse.ArgumentParser(); ap.add_argument('--reference',default='casefiles/audio_reference.wav'); ap.add_argument('--query',default='casefiles/audio_spliced.wav');ap.add_argument('--output',default='results/audio_metrics.json');a=ap.parse_args()
def load(path):
    with wave.open(path,'rb') as w:
        if w.getnchannels()!=1 or w.getsampwidth()!=2:raise ValueError('Expected 16-bit mono WAV')
        return w.getframerate(),struct.unpack('<'+'h'*w.getnframes(),w.readframes(w.getnframes()))
rate,ref=load(a.reference); rate2,dat=load(a.query)
if rate!=rate2:raise ValueError('Sample rates differ')
m=min(len(ref),len(dat));size=rate//4
windows=[]
for start in range(0,m,size):
    end=min(m,start+size)
    err=math.sqrt(sum((ref[i]-dat[i])**2 for i in range(start,end))/(end-start))/32768
    windows.append({'start_seconds':round(start/rate,3),'rms_reference_difference':round(err,6)})
metric={'reference':a.reference,'query':a.query,'sample_rate':rate,'windows':windows,'largest_difference_window':max(windows,key=lambda x:x['rms_reference_difference']),'caveat':'Comparing against a known clean sample reveals synthetic edits; it cannot prove a real recording is a deepfake.'}
out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(metric,indent=2));print(json.dumps(metric['largest_difference_window'],indent=2))
