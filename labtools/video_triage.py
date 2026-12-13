#!/usr/bin/env python3
"""Use ffprobe and ffmpeg framemd5 to compare controlled training video frames."""
import json,subprocess,argparse
from pathlib import Path
ap=argparse.ArgumentParser();ap.add_argument('--reference',default='casefiles/video_reference.mp4');ap.add_argument('--query',default='casefiles/video_temporal_edit.mp4');ap.add_argument('--output',default='results/video_metrics.json');a=ap.parse_args()
def probe(path):
    p=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,avg_frame_rate,width,height','-of','json',path],capture_output=True,text=True,check=True)
    return json.loads(p.stdout)
def frames(path):
    p=subprocess.run(['ffmpeg','-v','error','-i',path,'-f','framemd5','-'],capture_output=True,text=True,check=True)
    return [line.strip() for line in p.stdout.splitlines() if line and not line.startswith('#')]
r=frames(a.reference);q=frames(a.query)
m=min(len(r),len(q));different=sum(1 for i in range(m) if r[i].split(',')[-1]!=q[i].split(',')[-1])
metric={'reference':probe(a.reference),'query':probe(a.query),'reference_frames':len(r),'query_frames':len(q),'different_corresponding_frames':different,'caveat':'This is frame-level comparison with a known reference, not a reliable standalone deepfake classifier.'}
out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(metric,indent=2));print(json.dumps({'reference_frames':len(r),'query_frames':len(q),'different':different}))
