#!/bin/bash
# probe.sh EPDIR : reads EPDIR/candidates.txt (one Pexels id per line, # comments ok)
# writes EPDIR/probe/probe.tsv (id W H fps dur url) and EPDIR/probe/sheet_NN.jpg contact sheets for landscape >=3840 files
E=$1; mkdir -p $E/probe/f; T=$E/probe/probe.tsv; touch $T
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
grep -v '^#' $E/candidates.txt | awk '$1 ~ /^(px)?[0-9]+$/ {print $1, ($3 ~ /^http/ ? $3 : "-")}' | sort -u -k1,1 > /tmp/cand_pairs
while read id url; do
  grep -q "^$id	" $T && continue
  if [ "$url" != "-" ]; then
    loc="$url"
    if [[ "$url" == *pixabay.com* ]]; then curl -sS -m 120 -L -A "$UA" -e "https://pixabay.com/" -o /tmp/px_$id.mp4 -w "PXHTTP %{http_code} %{size_download}\n" "$url"; [ -s /tmp/px_$id.mp4 ] && loc=/tmp/px_$id.mp4; file /tmp/px_$id.mp4; head -c 200 /tmp/px_$id.mp4 | od -c | head -3; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate -of csv "$loc" < /dev/null; fi
    read W H F <<< $(timeout 60 ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0:s=' ' "$loc" 2>/dev/null | awk '{split($3,a,"/"); f=(a[2]>0)?int(a[1]/a[2]+0.5):0; print $1, $2, f}')
    W=${W:-0}; H=${H:-0}; F=${F:-0}
  else
  loc=$(curl -sS -m 40 -I -L -A "$UA" "https://www.pexels.com/download/video/$id/" | tr -d '\r' | awk 'tolower($1)=="location:"{l=$2} END{print l}')
  if [[ "$loc" =~ _([0-9]+)_([0-9]+)_([0-9]+)fps ]]; then W=${BASH_REMATCH[1]}; H=${BASH_REMATCH[2]}; F=${BASH_REMATCH[3]}; else W=0;H=0;F=0; fi
  fi
  d=0
  if [ "$W" -ge 1920 ] && [ "$H" -ge 1080 ] && [ "$W" -gt "$H" ]; then
    d=$(timeout 60 ffprobe -v error -show_entries format=duration -of csv=p=0 "$loc")
    for p in 0.1 0.5 0.9; do t=$(python3 -c "print(round(float('$d')*$p,2))"); timeout 90 ffmpeg -v error -ss $t -i "$loc" -frames:v 1 -vf scale=384:-2 -y /tmp/f_$p.jpg; done
    convert /tmp/f_0.1.jpg /tmp/f_0.5.jpg /tmp/f_0.9.jpg +append -gravity NorthWest -fill yellow -undercolor black -pointsize 22 -annotate +4+4 "$id  ${d%.*}s ${F}fps" $E/probe/f/$id.jpg
  fi
  pl="$loc"; [[ "$url" == *pixabay.com* ]] && pl="$url"; printf "%s\t%s\t%s\t%s\t%s\t%s\n" $id $W $H $F $d "$pl" >> $T
  echo "$id $W x $H $F $d"
done < /tmp/cand_pairs
# contact sheets, 8 rows each
ls $E/probe/f/*.jpg 2>/dev/null | sort > /tmp/list
split -l 8 -d /tmp/list /tmp/part_
for p in /tmp/part_*; do n=${p##*_}; convert $(cat $p) -append -quality 80 $E/probe/sheet_$n.jpg; done
echo PROBE_DONE
