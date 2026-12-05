"""YSK 2024 kesin sonuç PDF'lerinden (Türkiye geneli, tür başına) parti oylarını ve özet sayıları okur.
pypdf gerektirir (sistem Python'unda yoksa bir venv içinde çalıştırın).

  python3 -I docs/arastirma/scripts-yerel2024/kesin_pdf_ayristir.py data/raw/yerel2024/ham/ysk_kesin_pdf \
      data/raw/yerel2024/resmi_ulusal.csv
Çıktı: tur, kalem, oy   (kalem: parti adı ya da _kayitli/_kullanan/_gecerli)
"""
import csv, os, re, sys
from pypdf import PdfReader

DIZ, OUT = sys.argv[1:3]
TUR = {'BELEDIYEBASKANLIGI': 'bb', 'BELEDIYEMECLISUYELIGI': 'bm', 'ILGENELMECLISUYELIGI': 'igm',
       'BUYUKSEHIRBELEDIYEBASKANLIGI': 'bsb'}
SATIR = re.compile(r'^([\d.]+) ([\d,]+) ([\d.]+) ([\d,]+) ?([A-ZÇĞİÖŞÜ][A-ZÇĞİÖŞÜ \-]+?)\s*$')
w = csv.writer(open(OUT, 'w', newline='', encoding='utf-8'))
w.writerow(['tur', 'kalem', 'oy'])
for dosya, kod in TUR.items():
    metin = '\n'.join(p.extract_text() or '' for p in PdfReader(os.path.join(DIZ, dosya + '.pdf')).pages)
    satirlar = [s.strip() for s in metin.splitlines()]
    # özet blok: "SEÇİME KATILAN BAĞIMSIZ ADAY SAYISI" ardından kayıtlı, sandık, kullanan, katılım, geçerli
    i = next(k for k, s in enumerate(satirlar) if s.startswith('SEÇİME KATILAN BAĞIMSIZ'))
    sayi = [s for s in satirlar[i + 1:i + 8]]
    kayitli, _sandik, kullanan, _kat, gecerli = sayi[:5]
    for ad, v in (('_kayitli', kayitli), ('_kullanan', kullanan), ('_gecerli', gecerli)):
        w.writerow([kod, ad, int(v.replace('.', ''))])
    toplam = 0
    for s in satirlar:
        m = SATIR.match(s)
        if m:
            v = int(m.group(1).replace('.', ''))
            w.writerow([kod, m.group(5).strip(), v]); toplam += v
    print(kod, 'parti toplamı', toplam, 'geçerli', gecerli, file=sys.stderr)
