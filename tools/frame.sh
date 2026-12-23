#!/bin/bash
# frame.sh TAG ASSET SECONDS OUT.jpg : one full-size frame from a release asset, without downloading it whole
R=repos/tofayelap-sys/traveling-the-world-render
ID=$(gh api $R/releases/tags/$1 -q ".assets[]|select(.name==\"$2\").id")
U=$(curl -sS -o /dev/null -w '%{redirect_url}' -H "Authorization: Bearer $(gh auth token)" -H 'Accept: application/octet-stream' https://api.github.com/$R/releases/assets/$ID)
timeout 100 ffmpeg -nostdin -v error -y -ss $3 -i "$U" -frames:v 1 -q:v 2 "$4"
