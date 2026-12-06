#!/bin/bash
# search.sh EPDIR : for each line of EPDIR/queries.txt, fetch Pexels video search pages 1-3, append new ids to candidates.txt with the query
E=$1; UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
mkdir -p $E/probe
while IFS= read -r q; do
  [ -z "$q" ] && continue; qq=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$q")
  for pg in 1 2 3; do
    curl -sS -A "$UA" -H "Accept: text/html" "https://www.pexels.com/search/videos/$qq/?orientation=landscape&size=large&page=$pg" -o /tmp/s.html
    echo "$q p$pg: $(wc -c </tmp/s.html) bytes"
    grep -oE '/video/[a-z0-9-]+-[0-9]{5,9}/' /tmp/s.html | sort -u | while read u; do id=$(echo $u | grep -oE '[0-9]{5,9}/$' | tr -d /); grep -q "^$id\b" $E/candidates.txt || echo "$id $u # $q" >> $E/candidates.txt; done
  done
done < $E/queries.txt
wc -l $E/candidates.txt
