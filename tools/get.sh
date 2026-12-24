#!/bin/bash
# get.sh TAG ASSET DIR : download one release asset
R=repos/tofayelap-sys/traveling-the-world-render
ID=$(gh api $R/releases/tags/$1 -q ".assets[]|select(.name==\"$2\").id")
U=$(curl -sS -o /dev/null -w '%{redirect_url}' -H "Authorization: Bearer $(gh auth token)" -H 'Accept: application/octet-stream' https://api.github.com/$R/releases/assets/$ID)
curl -sS --retry 5 -C - -o "$3/$2" "$U"
