#!/bin/bash
S=/tmp/claude-0/s/121893866393/scratchpad
P=/home/user/hyperframes/ksa-laziness-shorts/v2
L=/home/user/hyperframes/skills/hyperframes/scripts/plugin-cli.mjs
ST=$S/work/render-v2-status.txt
: > $ST
mkdir -p "$P/renders/With series" "$P/renders/Without series"
for n in 01 02 03 04 05 06 07 08 09 10; do
  for v in series plain; do
    (cd $S && SERIES=$([ $v = plain ] && echo 0 || echo 1) python3 scripts/build_v2.py specs/part-$n.json $P/$v/part-$n src/video.webm work/faces.json assets_v2 >/dev/null)
  done
  t=$(python3 -c "import json,re;print(re.sub(r'[?…]|\.$','',json.load(open('$S/specs/part-$n.json'))['title_en']).strip())")
  for v in series plain; do
    if [ $v = series ]; then o="$P/renders/With series/Laziness Series - Part $n - $t.mp4"; else o="$P/renders/Without series/$n - $t.mp4"; fi
    b=$(date +%s)
    (cd $P/$v/part-$n && node $L render --fps 24 --output "$o" > $S/work/render-v2-$v-$n.log 2>&1)
    echo "$v-$n exit=$? $(( $(date +%s)-b ))s" >> $ST
  done
done
echo ALLDONE >> $ST
