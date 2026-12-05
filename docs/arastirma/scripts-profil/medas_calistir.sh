#!/bin/sh
# MEDAS işlerini sırayla çalıştırır. Kullanım: sh medas_calistir.sh <indirme_dizini> [is_adi ...]
# PLAYWRIGHT_DIR: playwright paketinin yolu (ör. .../node_modules/playwright). Google Chrome gerekir.
B=$(cd "$(dirname "$0")" && pwd)
OUT=$1; shift
mkdir -p "$OUT"
ISLER=${*:-$(ls $B/medas_isler | sed 's/\.json$//')}
for I in $ISLER; do
  [ -s "$OUT/$I.csv" ] && { echo "var: $I"; continue; }
  echo "== $I"; node $B/medas_cek.mjs $B/medas_isler/$I.json "$OUT" > "$OUT/$I.log" 2>&1
  grep -E "indirildi|HATA|YIL YOK" "$OUT/$I.log" | cut -c1-300
done
