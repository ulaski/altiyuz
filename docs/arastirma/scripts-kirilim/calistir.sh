#!/bin/sh
# Kırılım verisini yeniden üretir.
# 1) Vikipedi derlemesini boş bir geçici dizine indirir (güvenilmeyen veri).
# 2) wiki_secmen_kitleleri.py ile CSV'ye çevirir.
# 3) Elle toplanmış ham CSV'lerle (cikti/ham/a_*, b_*, c_*) birleştirir.
# Not: Vikipedi sayfası değişir; raporda kullanılan sürüm oldid=37958285.
#      Aynı sürümü almak için SAYFA_URL'de page= yerine oldid=37958285 kullanın.
set -eu
BURA=$(cd "$(dirname "$0")" && pwd)
GECICI=$(mktemp -d)
SAYFA_URL='https://tr.wikipedia.org/w/api.php?action=parse&oldid=37958285&prop=wikitext|revid&format=json&formatversion=2'
curl -s -A "Mozilla/5.0 (compatible; research-script)" -o "$GECICI/sayfa.json" "$SAYFA_URL"
H="$BURA/cikti/ham"
python3 -I "$BURA/wiki_secmen_kitleleri.py" "$GECICI/sayfa.json" "$H/wiki_secmen_kitleleri.csv"
python3 -I "$BURA/birlestir.py" "$BURA/cikti" \
  "$H/a_2025_2026_kirilimlar.csv" "$H/c_genc_katilim.csv" \
  "$H/b_2023_profil_gecis.csv" "$H/wiki_secmen_kitleleri.csv"
