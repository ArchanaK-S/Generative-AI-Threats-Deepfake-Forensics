#!/usr/bin/env python3
"""Create clearly labelled synthetic media for ICDFA AICS-204. No real persons or cloned voices."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import math, wave, struct, hashlib, json, shutil, subprocess
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'casefiles'; OUT.mkdir(exist_ok=True)
W,H=800,480
fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
try:
    font=ImageFont.truetype(fontfile,20)
    title_font=ImageFont.truetype(fontfile,31)
except OSError:
    font=ImageFont.load_default(); title_font=font
im=Image.new('RGB',(W,H),'#eaf1f7'); d=ImageDraw.Draw(im)
d.rectangle((0,0,W,75),fill='#0d3265')
d.text((28,20),'TRAINING MEDIA - SYNTHETIC',fill='white',font=title_font)
d.rounded_rectangle((45,105,755,424),radius=18,fill='white',outline='#d8e2eb',width=3)
d.text((75,135),'Simulated Security Operations Dashboard',fill='#142c4b',font=font)
for i,val in enumerate([115,172,140,206,158,225,182,128]):
    x=85+i*80
    d.rectangle((x,370-val,x+34,370),fill=['#0c83ce','#48a9de'][i%2])
d.line([(75,370),(725,370)],fill='#7c93a8',width=2)
d.text((73,397),'ICDFA  |  CASEFILE A  |  Synthetic training only',fill='#546879',font=font)
im.save(OUT/'image_reference.png')
im.save(OUT/'image_clean_recompressed.jpg', quality=68, subsampling=0)
# Construct visible compositing edit, not a real-person face-swap/deepfake
edited=im.copy(); ed=ImageDraw.Draw(edited)
ed.rectangle((415,190,725,265),fill='#ebf8ff',outline='#0d3265',width=3)
ed.text((434,202),'ALTERED REGION',fill='#b33434',font=font)
ed.text((434,233),'Synthetic overlay',fill='#0d3265',font=font)
edited.save(OUT/'image_edited.png')
# Include a differently processed image to demonstrate false positive risk
ImageEnhance.Contrast(im).enhance(1.14).save(OUT/'image_benign_adjustment.png')
# audio: purely synthetic tones, NOT cloned speech
RATE=16000; LENGTH=3.0; n=int(RATE*LENGTH)
def tone(t, hz=260):
    return 0.34*math.sin(2*math.pi*hz*t)+0.09*math.sin(2*math.pi*2*hz*t)
base=[tone(i/RATE) for i in range(n)]
# splice frequency shift in synthetic tone after 1.55 seconds; discontinuous by design
edit=base.copy()
for i in range(int(1.55*RATE),int(2.07*RATE)):
    edit[i]=0.32*math.sin(2*math.pi*520*(i/RATE))+0.04

def save_wav(path, values):
    with wave.open(str(path),'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE)
        w.writeframes(b''.join(struct.pack('<h',int(max(-0.99,min(.99,v))*32767)) for v in values))
save_wav(OUT/'audio_reference.wav',base)
save_wav(OUT/'audio_spliced.wav',edit)
# Video generated with ffmpeg only if available: six seconds, labelled simulation
if shutil.which('ffmpeg'):
    fr=OUT/'frames'; fr.mkdir(exist_ok=True)
    for i in range(36):
        frame=im.copy(); dr=ImageDraw.Draw(frame)
        dr.rectangle((570,300,735,335),fill='#fafafa')
        dr.text((577,305),f'FRAME: {i:02d}',fill='#253e5b',font=font)
        frame.save(fr/f'frame_{i:03d}.png')
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','6','-i',str(fr/'frame_%03d.png'),'-c:v','libx264','-pix_fmt','yuv420p',str(OUT/'video_reference.mp4')],check=True)
    # duplicate 3 frames to represent a temporal anomaly, not a generated talking head
    for i in range(15,18):
        shutil.copy2(fr/'frame_014.png', fr/f'frame_{i:03d}.png')
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','6','-i',str(fr/'frame_%03d.png'),'-c:v','libx264','-pix_fmt','yuv420p',str(OUT/'video_temporal_edit.mp4')],check=True)
    shutil.rmtree(fr)
files=[]
labels={'image_reference.png':'original synthetic reference','image_clean_recompressed.jpg':'benign re-encoding control','image_edited.png':'synthetically composited edit','image_benign_adjustment.png':'benign processing control','audio_reference.wav':'original synthetic test tone','audio_spliced.wav':'synthetically altered test tone','video_reference.mp4':'original synthetic video','video_temporal_edit.mp4':'video with deliberate repeated frames','synthetic_detector_scores.csv':'hypothetical classifier scores (teaching only)'}
for p in sorted(OUT.iterdir()):
    if p.is_file() and p.name!='training_manifest.json':
        files.append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size_bytes':p.stat().st_size,'ground_truth':labels[p.name]})
manifest={'lab_notice':'SIMULATED TRAINING ARTIFACTS ONLY. No real people and no voice cloning. This JSON is not a signed C2PA credential.','created_by':'ICDFA AICS-204 lab media generator','records':files}
(OUT/'training_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print(f'Generated {len(files)} casefiles in {OUT}')
