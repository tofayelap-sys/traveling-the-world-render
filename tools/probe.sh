#!/bin/bash
# probe.sh EPDIR : reads EPDIR/candidates.txt (one Pexels id per line, # comments ok)
# writes EPDIR/probe/probe.tsv (id W H fps dur url) and EPDIR/probe/sheet_NN.jpg contact sheets for landscape >=3840 files
E=$1; mkdir -p $E/probe/f; T=$E/probe/probe.tsv; touch $T
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
grep -v '^#' $E/candidates.txt | awk '{print $1, $2}' | grep -E '^(px)?[0-9]+' > /tmp/cands
while read id purl; do
  grep -q "^$id	" $T && continue
  if [[ "$id" == px* ]]; then
    loc="$purl"; IFS=, read W H R <<< "$(ffprobe -v error -user_agent "$UA" -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$loc" < /dev/null)"
    F=$(python3 -c "r='${R:-0/1}'.split('/'); print(round(float(r[0])/float(r[1] if len(r)>1 else 1)))" 2>/dev/null)
    W=${W:-0}; H=${H:-0}; F=${F:-0}
  else
  loc=$(curl -sS -I -L -A "$UA" "https://www.pexels.com/download/video/$id/" | tr -d '\r' | awk 'tolower($1)=="location:"{l=$2} END{print l}')
  if [[ "$loc" =~ _([0-9]+)_([0-9]+)_([0-9]+)fps ]]; then W=${BASH_REMATCH[1]}; H=${BASH_REMATCH[2]}; F=${BASH_REMATCH[3]}; else W=0;H=0;F=0; fi
  fi
  d=0
  if [ "$W" -ge 3840 ] && [ "$H" -ge 2160 ] && [ "$W" -gt "$H" ]; then
    d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$loc" < /dev/null)
    for p in 0.1 0.5 0.9; do t=$(python3 -c "print(round(float('$d')*$p,2))"); ffmpeg -nostdin -v error -ss $t -i "$loc" -frames:v 1 -vf scale=384:-2 -y /tmp/f_$p.jpg; done
    convert /tmp/f_0.1.jpg /tmp/f_0.5.jpg /tmp/f_0.9.jpg +append -gravity NorthWest -fill yellow -undercolor black -pointsize 22 -annotate +4+4 "$id  ${d%.*}s ${F}fps" $E/probe/f/$id.jpg
  fi
  printf "%s\t%s\t%s\t%s\t%s\t%s\n" $id $W $H $F $d "$loc" >> $T
  echo "$id $W x $H $F $d"
done < /tmp/cands
# contact sheets, 8 rows each
ls $E/probe/f/*.jpg 2>/dev/null | sort > /tmp/list
split -l 8 -d /tmp/list /tmp/part_
for p in /tmp/part_*; do n=${p##*_}; convert $(cat $p) -append -quality 80 $E/probe/sheet_$n.jpg; done
echo PROBE_DONE
