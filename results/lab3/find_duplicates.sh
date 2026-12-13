#!/bin/bash
for f in video_reference.mp4 video_temporal_edit.mp4; do
  echo "== $f"
  ffmpeg -v error -i ~/AICS204/casefiles/$f -f framemd5 - | grep -v '^#' | awk -F, '{gsub(/ /,"",$NF); print NR-1, $NF}' | sort -k2 | uniq -f1 -D
done
