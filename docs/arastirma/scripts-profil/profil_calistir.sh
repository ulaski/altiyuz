#!/bin/sh
# Bölge profili tablosunun yeniden üretimi (repo kökünden: sh docs/arastirma/scripts-profil/profil_calistir.sh)
# Gerekenler: python3, node, Google Chrome, playwright paketi (PLAYWRIGHT_DIR=.../node_modules/playwright),
# repo node_modules içinde mapshaper. calisma_*, sege_*, kimlik_* tabloları kendi betikleriyle üretilir
# (calisma_indir.sh, sege_ayristir.py, kimlik_tablolari_uret.py); bu betik onların çıktılarını kullanır.
set -e
B=docs/arastirma/scripts-profil
W=${W:-/tmp/profil-calisma}
mkdir -p $W/indir-medas $W/indir-eurostat
python3 -I $B/medas_isler_uret.py $B/medas_isler
sh $B/medas_calistir.sh $W/indir-medas                      # TÜİK MEDAS (ADNKS, Ulusal Eğitim) ~30-40 dk
python3 -I $B/profil_eurostat.py $W/indir-eurostat $B/cikti/calisma_tarim_il.csv $B/cikti/eurostat_il.csv
node $B/profil_alan.mjs $B/cikti/alan_km2.csv
python3 -I $B/profil_medas_temiz.py $W/indir-medas $B/cikti
python3 -I $B/profil_bolge.py $W/indir-medas
