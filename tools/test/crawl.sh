#!/bin/sh
# crawl.sh <base> <pages-file>: fetch each page, then every internal href and
# src on it; print FAIL lines for non-200, and a summary.
base=$1
pages=$2
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
: > "$tmp/targets"
fail=0
while read -r url; do
  code=$(curl -s -o "$tmp/page" -w '%{http_code}' "$url")
  [ "$code" = 200 ] || { echo "FAIL page $code $url"; fail=$((fail+1)); continue; }
  dir=${url%/*}/
  grep -oE '(href|src)="[^"]*"' "$tmp/page" | sed -E 's/^(href|src)="//; s/"$//' |
  while read -r t; do
    case $t in
      http://127.0.0.1*) echo "$t|$url" ;;
      http*|mailto:*|data:*|javascript:*|\#*) ;;
      /*) echo "$base$t|$url" ;;
      *) echo "$dir$t|$url" ;;
    esac
  done >> "$tmp/targets"
done < "$pages"
sed 's/#[^|]*|/|/' "$tmp/targets" | sort -u -t'|' -k1,1 > "$tmp/uniq"
n=0
while IFS='|' read -r t from; do
  n=$((n+1))
  code=$(curl -sL -o /dev/null -w '%{http_code}' "$t")
  [ "$code" = 200 ] || { echo "FAIL link $code $t (from $from)"; fail=$((fail+1)); }
done < "$tmp/uniq"
echo "pages $(wc -l < "$pages"), distinct internal targets $n, failures $fail"
