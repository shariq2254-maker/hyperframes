#!/bin/bash
P=/home/user/hyperframes/ksa-laziness-shorts; L=/home/user/hyperframes/skills/hyperframes/scripts/plugin-cli.mjs; W=/tmp/claude-0/s/121893866393/scratchpad/work
for n in 01 02 03 04 05 06 07 08 09 10; do
  t=$(python3 -c "import json;print(json.load(open('/tmp/claude-0/s/121893866393/scratchpad/specs/part-$n.json'))['title_en'].replace('…','').rstrip('.').replace('?',''))")
  for v in series plain; do
    if [ $v = series ]; then d=$P/part-$n; o="$P/renders/With series/Laziness Series - Part $n - $t.mp4"; else d=$P/plain/part-$n; o="$P/renders/Without series/$n - $t.mp4"; fi
    [ -f "$o" ] && continue
    s=$(date +%s); (cd $d && node $L render --fps 24 --output "$o" > $W/render-$v-$n.log 2>&1)
    echo "$v-$n exit=$? $(( $(date +%s)-s ))s" >> $W/render-status.txt
  done
done
echo ALLDONE >> $W/render-status.txt
