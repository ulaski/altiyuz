#!/bin/sh
# Seçmen verisi araştırmasının yeniden üretimi (macOS; Vision/PDFKit için swiftc gerekir).
# İndirilen her dosya kendi boş dizinine konur; Python betikleri -I ile çalışır.
# PDF metni/görüntüsü için pypdf + pdfplumber içeren bir sanal ortam kullanıldı (VENV).
set -e
REPO=$(cd "$(dirname "$0")/../../.." && pwd)
B=$REPO/docs/arastirma/scripts-secmen
W=${W:-/tmp/secmen-calisma}; VENV=${VENV:-$W/venv}
UA="Mozilla/5.0 (research script)"
mkdir -p $W/bin $W/out
[ -x $VENV/bin/python ] || { python3 -m venv $VENV && $VENV/bin/pip install -q pypdf; }
swiftc -O -o $W/bin/ocr $B/ocr.swift

# 1) YSK 2023/1255 kesin sonuç kararı (RG 30.05.2023, 32206 mük.) → sayfa görüntüleri → OCR → çevre tabloları
mkdir -p $W/indir-rg2023 && curl -sSL -A "$UA" -o $W/indir-rg2023/rg.pdf https://www.resmigazete.gov.tr/eskiler/2023/05/20230530M1-1.pdf
mkdir -p $W/rgimg && $VENV/bin/python -I -c "
import pypdf,sys
r=pypdf.PdfReader(sys.argv[1])
for i,p in enumerate(r.pages):
    for j,im in enumerate(p.images):
        open(f'{sys.argv[2]}/p{i:03d}_{j}.'+im.name.split('.')[-1],'wb').write(im.data)" $W/indir-rg2023/rg.pdf $W/rgimg
$W/bin/ocr $W/rgimg $W/rgocr > /dev/null
python3 -I $B/parse_rg2023.py $W/rgocr $W/out
python3 -I $B/parti_tamamla.py $W/out/ysk2023_cevre.csv $W/out/ysk2023_cevre_parti.csv $W/out/ysk2023_cevre_parti_tam.csv
python3 -I $B/dhondt_dogrula.py $REPO $W/out/ysk2023_cevre_parti_tam.csv
python3 -I $B/bolge_karsilastir.py $REPO $W/out/ysk2023_cevre.csv $W/out

# 2) YSK Seçmen Kütüğü Genel Müdürlüğü seçim istatistikleri (2020-2024) → il bazında kütük, tahmin
mkdir -p $W/indir-yskist && curl -sSL -A "$UA" -o $W/indir-yskist/k.pdf "https://www.ysk.gov.tr/doc/dosyalar/docs/SE%C3%87%C4%B0M-%C4%B0STAT%C4%B0ST%C4%B0K-2020_2024-TR-11-11-2025.pdf"
$VENV/bin/python -I -c "
import pypdf,sys
r=pypdf.PdfReader(sys.argv[1]); open(sys.argv[2],'w').write('\n=====PAGE\n'.join(p.extract_text() for p in r.pages))" $W/indir-yskist/k.pdf $W/indir-yskist/k.txt
python3 -I $B/secmen_tahmin.py $W/indir-yskist/k.txt $W/out/ysk2023_cevre.csv $REPO $W/out/secmen_tahmin.csv

# 3) ADNKS il nüfusları (Vikipedi API) → 2839 md. 4 dağılımı
mkdir -p $W/indir-wp
for L in en tr; do
  T=$([ $L = en ] && echo "Provinces of Turkey" || echo "Türkiye'nin illeri")
  curl -sS -A "$UA" -G "https://$L.wikipedia.org/w/api.php" --data-urlencode action=query --data-urlencode "titles=$T" \
    --data-urlencode prop=revisions --data-urlencode "rvprop=content|ids|timestamp" --data-urlencode rvslots=main \
    --data-urlencode format=json --data-urlencode redirects=1 -o $W/indir-wp/$L-iller.json
done
python3 -I $B/sandalye_dagilim.py $REPO $W/indir-wp/en-iller.json $W/indir-wp/tr-iller.json
