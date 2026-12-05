"""SGK yillik zip'inden Bolum 1 ve Bolum 2 xlsx'lerini b1.xlsx / b2.xlsx olarak cikarir (dosya adlari cp857).
  python3 -I calisma_sgk_zipac.py sgk.zip CIKTI_DIZINI
"""
import sys, os, zipfile
z = zipfile.ZipFile(sys.argv[1])
for info in z.infolist():
    try: name = info.filename.encode('cp437').decode('cp857')
    except Exception: name = info.filename
    tag = 'b1' if 'M 1 ' in name else 'b2' if 'M 2 ' in name else None
    if tag:
        with open(os.path.join(sys.argv[2], tag + '.xlsx'), 'wb') as f: f.write(z.read(info.filename))
        print(tag, name)
