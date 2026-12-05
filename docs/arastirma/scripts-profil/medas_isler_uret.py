"""MEDAS iş tanımlarını (medas_isler/*.json) üretir. Kullanım: python3 -I medas_isler_uret.py <cikti_dizini>"""
import json, os, sys

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
ADNKS = "Adrese Dayalı Nüfus Kayıt Sistemi Sonuçları"
YIL = ["2025", "2023", "2018"]
METRO = ["İSTANBUL", "ANKARA", "İZMIR", "BURSA"]
YAS = ["0-4", "5-9", "10-14", "15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54",
       "55-59", "60-64", "65-69", "70-74", "75-79", "80-84", "85-89", "90+"]
EGT = ["Okuma Yazma Bilmeyen", "Okuma Yazma Bilen Fakat Bir Okul Bitirmeyen", "İlkokul", "İlköğretim",
       "Ortaokul Veya Dengi Meslek Ortaokul", "Lise Ve Dengi Meslek Okulu", "Yüksekokul Veya Fakülte",
       "Yüksek Lisans (5 Veya 6 Yıllık Fakülteler Dahil)", "Doktora", "Bilinmeyen"]
EGT_YAS = ["25-29", "30-34", "35-39", "40-44", "45-49", "50-54", "55-59", "60-64", "65+"]
# plaka sırası (MEDAS listesi bu sırada)
ILLER = ("Adana Adıyaman Afyonkarahisar Ağrı Amasya Ankara Antalya Artvin Aydın Balıkesir Bilecik Bingöl Bitlis "
         "Bolu Burdur Bursa Çanakkale Çankırı Çorum Denizli Diyarbakır Edirne Elazığ Erzincan Erzurum Eskişehir "
         "Gaziantep Giresun Gümüşhane Hakkari Hatay Isparta Mersin İstanbul İzmir Kars Kastamonu Kayseri Kırklareli "
         "Kırşehir Kocaeli Konya Kütahya Malatya Manisa Kahramanmaraş Mardin Muğla Muş Nevşehir Niğde Ordu Rize "
         "Sakarya Samsun Siirt Sinop Sivas Tekirdağ Tokat Trabzon Tunceli Şanlıurfa Uşak Van Yozgat Zonguldak "
         "Aksaray Bayburt Karaman Kırıkkale Batman Şırnak Bartın Ardahan Iğdır Yalova Karabük Kilis Osmaniye Düzce").split()
assert len(ILLER) == 81

isler = []
def ekle(ad, **k):
    isler.append(dict(ad=ad, **k))

for duz, ek in [("ilce", dict(duzey="İlçe Düzeyi", iller=METRO)), ("il", dict(duzey="İBBS3 (İl Düzeyi)"))]:
    ekle(f"yas_{duz}", konu=ADNKS, gosterge="İl ve İlçe Nüfusları", kirilim=["Yaş Grubu"],
         kirilimSec={"Yaş Grubu": YAS}, yillar=YIL, **ek)
    ekle(f"koysehir_{duz}", konu=ADNKS, gosterge="İl ve İlçe Nüfusları", kirilim=["Köy/Şehir"],
         kirilimSec={"Köy/Şehir": ["Şehir", "Köy"]}, yillar=YIL, **ek)
    ekle(f"egitim_{duz}", konu="Ulusal Eğitim İstatistikleri", gosterge="Bitirilen Eğitim Düzeyi",
         kirilim=["Eğitim Düzeyi", "Yaş Grubu", "6+ veya 15+"],
         kirilimSec={"Eğitim Düzeyi": EGT, "Yaş Grubu": EGT_YAS}, yillar=YIL, **ek)
    ekle(f"hane_{duz}", konu=ADNKS, gosterge="Ortalama hanehalkı büyüklüğü", kirilim=[], yillar=YIL, **ek)
ekle("kayit_ilce", konu=ADNKS, gosterge="İkamet edilen ilçeye göre nüfusa kayıtlı olunan il",
     kirilim=["Nüfusa Kayıtlı Olunan İl"], kirilimSec={"Nüfusa Kayıtlı Olunan İl": ILLER}, yillar=YIL,
     duzey="İlçe Düzeyi", iller=METRO)
# il düzeyinde MEDAS bu göstergeyi düzey = nüfusa kayıtlı il, kırılım = ikamet edilen il olarak veriyor
ekle("kayit_il", konu=ADNKS, gosterge="İkamet edilen ile göre nüfusa kayıtlı olunan il",
     kirilim=["İkamet Edilen İl"], kirilimSec={"İkamet Edilen İl": ILLER}, yillar=YIL,
     duzey="İBBS3 (İl Düzeyi)")
ekle("nufus_ilce_tum", konu=ADNKS, gosterge="İl ve İlçe Nüfusları", kirilim=[], yillar=YIL,
     duzey="İlçe Düzeyi", iller=["HEPSİ"])
for i in isler:
    json.dump(i, open(os.path.join(out, i["ad"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(isler), "iş yazıldı")
