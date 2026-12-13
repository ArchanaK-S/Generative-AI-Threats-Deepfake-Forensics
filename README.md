# AICS-204 Generative AI Threats & Deepfake Forensics Laboratory

**Analyst:** Archana K S  |  **Student ID:** 2026/AICDF/16738   |  **Case ID:** AICS204-CASE01  

This repository holds my completed work for the AICS-204 practical laboratory assessment: a forensic examination of simulated, AI-style manipulated media (images, audio and video) and the related provenance records.

The work was done in an Ubuntu Server 26.04.1 LTS laboratory (VirtualBox, private NAT network) reached over SSH from a separate Ubuntu workstation. **All evidence is synthetic training material. No real people or voices are involved.**

## Repository contents

| Folder / file | What it holds |
|---|---|
| `report/` | Final forensic report (PDF) |
| `worksheets/` | Chain of custody, media-analysis matrix, findings template |
| `labtools/` | Supplied scripts, plus my own additions: `image_localise.py` and `make_custody.sh` |
| `results/` | My regenerated outputs: hash inventory, provenance check, and the lab 2, lab 3 and lab 4 results |
| `logs/` | Raw terminal session logs for the laboratories |

## Laboratory environment

| | Server | Workstation |
|---|---|---|
| Host name | aics-server | aics-workstation |
| OS | Ubuntu Server 26.04.1 LTS | Ubuntu 26.04.1 LTS desktop |
| User | trainee | analyst |
| Address | 10.0.2.4 | 10.0.2.6 |
| Network | VirtualBox NAT Network `AICS204-Lab` | VirtualBox NAT Network `AICS204-Lab` |

Tools: ExifTool 13.50, FFmpeg/ffprobe, Python 3 with Pillow. Times are reported in WAT (UTC+1); the server clock runs in UTC.

## Summary of findings

| Evidence | Finding | Confidence |
|---|---|---|
| `image_edited.png` | Localised edit in one rectangle (x 415 to 726, y 190 to 266); 6.16% of pixels differ from the reference by more than 10 | High, within the lab |
| `image_clean_recompressed.jpg` | Benign JPEG re-encoding (0.17% of pixels differ by more than 30) | High, within the lab |
| `image_benign_adjustment.png` | Benign global contrast change (28.26% differ by more than 10, none by more than 30) | High, within the lab |
| `audio_spliced.wav` | Differs from the reference between about 1.5 s and 2.25 s; this is a splice, not a voice-clone test | High that it differs |
| `video_temporal_edit.mp4` | Frames 14 and 15 are identical (repeated frame, about 2.33 s to 2.5 s). 35 of 36 frame hashes differ only because of re-encoding | Moderate to high |
| Provenance | 9 of 9 records match the manifest. The manifest is a plain JSON hash list, not a signed C2PA credential, and no embedded content credentials were found | High for integrity, none for authorship |

## Evidence integrity

The lab package `casefiles.zip` (325,893 bytes) had the same SHA-256 on the workstation and on the server:

`73caa4f1c5e301cdb1a327ef2c0e2d2bf5028fcc200666fce9345d13a9800561`

The evidence files are not included in this repository. Their SHA-256 values, recorded before analysis and unchanged afterwards:

| ID | File | SHA-256 |
|---|---|---|
| EV01 | audio_reference.wav | `d72ba7c99418eacd46100c64326498f0e2161d60f0ea9d9cb9b319823dfad162` |
| EV02 | audio_spliced.wav | `48fe4613c9a6811b25a3eef73dda6f54e820eb698aff98616dd4bc11eaedb94f` |
| EV03 | image_benign_adjustment.png | `d1475eb4824d0246e215e2d96945c75c7908e89c983612e84f85058e845d1a52` |
| EV04 | image_clean_recompressed.jpg | `104822e55416a4c9a4d33a0c4a32a50810464f134b45cb167a27211043279424` |
| EV05 | image_edited.png | `e5bde3b4868d9d9d0a527b472fda45b8bddc6a159860ea7da73ade6dc9954b41` |
| EV06 | image_reference.png | `746d8a6050aa4d0a9d7c7e8261fccef18e54e91b4406057ec3bd137bb84f4189` |
| EV07 | synthetic_detector_scores.csv | `ebfc544f745c2a511f430ae720f35fc3d1a44d4365e517b97e5a79252c7e8c74` |
| EV08 | training_manifest.json | `5586ab268c6aa450cbf88c38a6837abe3f2649ee3b024e6e42cac2202744fa15` |
| EV09 | video_reference.mp4 | `2baa0764d43d5986db32ed5d9d41d3c90fb972210226450480af63fd31762ebe` |
| EV10 | video_temporal_edit.mp4 | `68a9d3d5852823f3726af9d61b6df01a3007bb090554160ec510003a487317a6` |

## Reproducing the checks

On a machine that has the supplied `casefiles/` folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python labtools/hash_inventory.py
python labtools/provenance_check.py
python labtools/image_triage.py --reference casefiles/image_reference.png --query casefiles/image_edited.png --output results/lab2/edited
python labtools/image_localise.py --query casefiles/image_edited.png --output results/lab2/localise_image_edited.json
python labtools/audio_triage.py --output results/lab3/audio_metrics.json
python labtools/video_triage.py --output results/lab3/video_metrics.json
python labtools/validation_metrics.py --threshold 0.50
```

The unit tests regenerate the case files, so run them in a separate scratch copy and never inside the evidence folder.

## My additions to the supplied tools

- `labtools/image_localise.py` reports how many pixels changed at two thresholds and the bounding box of the changes (Pillow only).
- `labtools/make_custody.sh` builds the chain-of-custody CSV from the recorded hash listing.

## Limitations

- Every finding depends on having a known reference file.
- The media are simple synthetic files. I did not test voice cloning, face swapping or any real deepfake detector.
- Hash verification shows integrity, not authorship, and the C2PA marker search was a crude byte match, not signature validation.
- The detector-metrics workbook has 12 hypothetical rows and says nothing about real detector accuracy.

## Security note

This repository contains no private keys, passwords or access tokens, and it does not contain the instructor's pre-made sample results.
