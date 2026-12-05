#!/bin/sh
# calisma_* verilerinin indirme adimlari. Kullanim: sh calisma_indir.sh KOK_DIZIN (her kaynak kendi alt dizinine iner)
set -e
K=${1:?kok dizin}; UA="Mozilla/5.0 (research script)"; H=$(cd "$(dirname "$0")" && pwd)
# SGK yilliklari (zip; icindeki Bolum 1 ve Bolum 2 xlsx kullanilir). f= kimlikleri yillik sayfasindan (2026-12 itibariyla).
for p in 2025:cebae149-a5ac-41ba-8a5a-cbaf2af17dcb 2024:c3ebc2d5-76f2-4f9f-ba03-4ddc2e7ecfe5 \
         2023:145c9e77-c96e-4837-a51b-a8d7178f79d4 2018:2d4444ce-96cd-420f-a6b6-fd29c3d328f6; do
  y=${p%%:*}; f=${p#*:}; mkdir -p "$K/sgk$y"
  curl -sL -A "$UA" -o "$K/sgk$y/sgk.zip" "https://www.sgk.gov.tr/download/downloadfile?f=$f.zip&d=b449b3c3-1c9f-4c33-bc21-d317d29e97a4"
done
# Eurostat
B="https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"; G=""
for g in TR TR10 TR21 TR22 TR31 TR32 TR33 TR41 TR42 TR51 TR52 TR61 TR62 TR63 TR71 TR72 TR81 TR82 TR83 TR90 TRA1 TRA2 TRB1 TRB2 TRC1 TRC2 TRC3; do G="$G&geo=$g"; done
mkdir -p "$K/eurostat" "$K/eurostat3" "$K/yok"
curl -s -A "$UA" -o "$K/eurostat/lfu3rt.json" "$B/lfst_r_lfu3rt?format=JSON&lang=EN&sex=T&isced11=TOTAL&age=Y_GE15&age=Y15-74&age=Y15-24$G"
curl -s -A "$UA" -o "$K/eurostat/lfe2emprt.json" "$B/lfst_r_lfe2emprt?format=JSON&lang=EN&sex=T&age=Y_GE15&age=Y15-64$G"
curl -s -A "$UA" -o "$K/eurostat/lfp2actrt.json" "$B/lfst_r_lfp2actrt?format=JSON&lang=EN&sex=T&sex=F&age=Y_GE15&age=Y15-64$G"
curl -s -A "$UA" -o "$K/eurostat/lfe2en2.json" "$B/lfst_r_lfe2en2?format=JSON&lang=EN&sex=T&age=Y_GE15$G"
curl -s -A "$UA" -o "$K/eurostat3/gva3.json" "$B/nama_10r_3gva?format=JSON&lang=EN&geoLevel=nuts3&unit=CP_MNAC&nace_r2=TOTAL&nace_r2=A&nace_r2=B-E&nace_r2=C&nace_r2=F&nace_r2=G-J&nace_r2=K-N&nace_r2=O-U&sinceTimePeriod=2015"
# YOK (ZK uygulamasi, tarayicisiz)
python3 -I "$H/calisma_yok_indir.py" "$K/yok" 2017-2018 2018-2019 2022-2023 2023-2024 2024-2025 2025-2026
# Sonra: calisma_sgk_zipac.py (zip->b1/b2.xlsx), calisma_sgk.py, calisma_yok.py, calisma_eurostat_isgucu.py, calisma_tarim.py
