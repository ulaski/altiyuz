"""kimlik_*.csv dosyalarının kaynak künyelerini kimlik_kaynaklar.csv'ye yazar.

Kullanım:
    python3 -I kimlik_kaynaklar_yaz.py <cikti_dizini>

"dosya" sütunu boş olan satırlar: incelenen ama ayrı CSV üretilmeyen
(yalnızca ulusal sayı veren, tekrar eden ya da erişilemeyen) kaynaklardır.
"""
import csv
import os
import sys

BASLIK = ["dosya", "kaynak", "url", "yil", "duzey", "yontem", "not"]

SATIRLAR = [
    ("kimlik_bolge_il_esleme.csv",
     "Türetilmiş eşleme: public/data/bolgeler.json (NUTS-1); BETAM Araştırma Notu 09/49 dipnot 2 (TNSA 5 bölge); en.wikipedia '1965 Turkish census' il tablosu dipnotları (1965 ebeveyn il)",
     "https://betam.bahcesehir.edu.tr/wp-content/uploads/2009/10/ArastirmaNotu049.pdf",
     "2009 (TNSA bölge listesi)", "il (81)",
     "eşleme tablosu",
     "tnsa5_bolge: BETAM listesinde Yalova ve Erzurum yok; bu ikisi coğrafi komşulukla atandı ve '(liste dışı)' ile işaretli. il1965_ebeveyn: 1965'ten sonra kurulan 14 il, merkez ilçesinin 1965'te bağlı olduğu ile atandı; çok ebeveynli iller (Batman, Şırnak, Düzce, Karabük) için diğer ebeveynler ayrı sütunda. TDHS 1993 bölgelerinin TNSA 2003 ile aynı olduğu varsayımdır, doğrulanmadı."),
    ("kimlik_anadil1965_il67.csv",
     "DİE 1965 Genel Nüfus Sayımı ana dil tablosu; aktaran: Ahmet Buran (2012) Türkiye'de Diller ve Etnik Gruplar; aktaran: en.wikipedia '1965 Turkish census' (Provincial level tablosu)",
     "https://en.wikipedia.org/w/index.php?title=1965_Turkish_census&action=raw",
     "veri 1965; Wikipedia erişimi 2026-12", "il (1965 sınırları, 67 il)",
     "nüfus sayımı, ana dil (L1) beyanı; tam sayım",
     "Sayılar Wikipedia tablosundan ayrıştırıldı, birincil DİE yayını görülmedi. Tabloda yalnızca 13 dil var; paylar bu 13 dilin toplamına (31,25 milyon) bölünerek hesaplandı (1965 toplam nüfusu 31,39 milyon). Ulusal toplam Kürtçe 2.212.216, Zazaca 152.008. 1965 sayımının ana dil verisinin Kürtçe konuşanları eksik saydığı literatürde tartışılır (ör. Mutlu 1996 düzeltme uygular; Tunceli'de sayım %22,9 Kürtçe+Zazaca verirken Mutlu ortalaması %55,9). Lisans: Wikipedia metni CC BY-SA 4.0; sayım verisi resmi istatistik."),
    ("kimlik_anadil1965_il81.csv",
     "kimlik_anadil1965_il67.csv'den türetildi",
     "", "veri 1965", "il (81; yeni iller ebeveyn il değerini alır)",
     "ebeveyn il atama",
     "sinir_ayni=0 olan 14 il için değer ebeveyn ilin 1965 payıdır; il düzeyinde gerçek ölçüm değildir."),
    ("kimlik_kurt_mutlu1996_hazama2003_il67.csv",
     "Hazama, Yasushi (2003) 'Social cleavages and electoral support in Turkey: toward convergence?', The Developing Economies 41(3): 362-387, Ek I; kaynak olarak Mutlu, Servet (1996) 'Ethnic Kurds in Turkey: A Demographic Study', IJMES 28(4): 517-541",
     "https://ir.ide.go.jp/record/28763/files/ZDE200309_005.pdf",
     "2003 (Mutlu 1996); veri 1965 ve 1990", "il (67)",
     "demografik tahmin: Mutlu 1965 sayımı ana dil verisini düzeltip doğurganlık/göç varsayımlarıyla 1990'a projekte eder; Hazama iki yılın ortalamasını verir",
     "Sütun Mutlu'nun 1965 ve 1990 il tahminlerinin ortalamasıdır (%), 1990 değeri değildir. Ankara, İstanbul, İzmir için Sirkeci (2000)'deki Mutlu 1965/1990 değerlerinin ortalamasıyla tutarlı (5,29 / 5,46-5,47 / 3,98). Mutlu'nun özgün il tablosu görülmedi (IJMES, ücretli). Hata payı verilmemiş."),
    ("kimlik_kurt_mutlu1996_hazama2003_il81.csv",
     "kimlik_kurt_mutlu1996_hazama2003_il67.csv'den türetildi", "", "veri 1965/1990 ort.",
     "il (81; yeni iller ebeveyn il değerini alır)", "ebeveyn il atama",
     "sinir_ayni=0 olan 14 il gerçek ölçüm değildir."),
    ("kimlik_alevi_koy_andrews1989_il67.csv",
     "Hazama (2003) Ek I 'Number of Alevi villages'; kaynak: Peter Alford Andrews (ed.) (1989) Ethnic Groups in the Republic of Turkey, Wiesbaden: Ludwig Reichert",
     "https://ir.ide.go.jp/record/28763/files/ZDE200309_005.pdf",
     "1989 (Andrews); 2003 (Hazama)", "il (67)",
     "etnografik derleme: Alevi köy SAYISI (nüfus payı değil)",
     "Nüfus payı değildir; köy sayısı köy büyüklüğünü ve kentlere göçü yansıtmaz. Andrews derlemesinin kapsamı ve güncelliği tartışmalıdır. Kaynağı açık il düzeyi Alevi NÜFUS PAYI tahmini bulunamadı."),
    ("kimlik_kurt_mutlu1996_metropol.csv",
     "Sirkeci, İbrahim (2000) 'Exploring the Kurdish Population in the Turkish Context', Genus 56(1-2), s.149 vd., dipnot 10; kaynak Mutlu (1996) s.526-7, 539-40",
     "https://www.protobulgarians.com/Drugi%20temi/Sirkeci_2000_exploringtheKurdish_Genus.pdf",
     "2000; veri 1965 ve 1990", "il (3 büyükşehir)",
     "Mutlu (1996) demografik tahmini (ikincil aktarım)",
     "PDF üçüncü taraf sitede barınan kopya; dergi sürümüyle karşılaştırılmadı."),
    ("kimlik_kurt_konda2006_2008_bolge.csv",
     "KONDA / Bekir Ağırdır (Kasım 2008) 'Kürtler ve Kürt Sorunu' s.5 tablo; aynı sayılar KONDA (2010) 'Kürt Meselesini Yeniden Düşünmek' s.20 ve KONDA Biz Kimiz'10 'Kürt Meselesi'nde Algı ve Beklentiler' (2011) s.15-16'da tekrarlanır",
     "https://serdargunes.wordpress.com/wp-content/uploads/2015/08/2008_11_konda_kurtler_ve_kurt_sorunu.pdf",
     "2008; veri Eylül 2006 (Biz Kimiz, 47.958 görüşme, 79 il) + Nisan 2008 (Hayat Tarzları, 6.482 görüşme, 41 il)",
     "bölge (İBBS/NUTS-1, 12 bölge; il listesi için kimlik_bolge_il_esleme.csv nuts1)",
     "anket öz-beyanı: 'kendinizi ne olarak hissediyorsunuz' Kürt/Zaza yanıtı ve/veya ana dili Kürtçe/Zazaca (KONDA düzeltmesi), yüz yüze, hane",
     "kurt_pay_bolge_ici: bölge nüfusu içinde Kürt+Zaza %; kurtlerin_bolgelere_dagilimi: Türkiye'deki Kürtlerin bölgelere dağılımı %. Tablonun 'Toplam' satırı 15,7 (KONDA'nın çocuklar dahil ulusal tahmini; 18+ oranı 13,4) - bölge paylarının 18+ mı tüm nüfus mu olduğu raporda açık değil. Bölge düzeyi hata payı verilmemiş. 2010/2011 raporları tabloyu 'KONDA bölge verileri' diye tekrarlar; 2010 anketinin (10.393 görüşme, 59 il) kendi bölge tablosu yayımlanmamış görünüyor. Dosya resmi KONDA sitesinde değil, üçüncü taraf kopya; 2010 sürümü archive.org'dan doğrulandı: https://web.archive.org/web/20160122110447/http://www.konda.com.tr/tr/raporlar/2010_12_KONDA_Kurt_Meselesini_Yeniden_Dusunmek.pdf ; 2011 tam rapor: https://konda.com.tr/wp-content/uploads/2017/02/2011_06_KONDA_Kurt_Meselesinde_Algi_ve_Beklentiler.pdf (archive.org kopyası). Lisans belirtilmemiş (KONDA telif)."),
    ("kimlik_kurt_sirkeci2000_tdhs1993_5bolge.csv",
     "Sirkeci, İbrahim (2000) 'Exploring the Kurdish Population in the Turkish Context', Genus 56(1-2), s.156 Tablo 3 ve metin",
     "https://www.protobulgarians.com/Drugi%20temi/Sirkeci_2000_exploringtheKurdish_Genus.pdf",
     "2000; veri 1965 (sayım) ve 1993 (TNSA/TDHS 1993)",
     "bölge (TNSA 5 bölge: Batı/Güney/Orta/Kuzey/Doğu; il listesi kimlik_bolge_il_esleme.csv tnsa5_bolge)",
     "TDHS 1993 hane anketi: kadın görüşmecinin ve yakınlarının ana dili sorularından türetilen Kürt hane; ulusal tahminler %15,2-17,8 arası",
     "kurt_pay_* sütunları metinde yuvarlak verilmiş bölge içi paylardır. Yazar en yüksek tahmini (6 sorudan herhangi birinde Kürtçe = %17,8) 'siyasi ağırlıklı' oran olarak kullandığını belirtir. 1993 bölge tanımının TNSA 2003 listesiyle aynı olduğu varsayıldı. N=823 Kürt hane / 5.716 birey."),
    ("kimlik_kurtce_betam2009_tnsa2003_5bolge.csv",
     "Gürsel, S., Uysal-Kolaşin, G., Altındağ, O. (2009) 'Anadili Türkçe olan nüfus ile Kürtçe olan nüfus arasında eğitim uçurumu var', BETAM Araştırma Notu 09/49",
     "https://betam.bahcesehir.edu.tr/wp-content/uploads/2009/10/ArastirmaNotu049.pdf",
     "2009; veri TNSA 2003", "bölge (TNSA 5 bölge)",
     "Hacettepe TNSA 2003 hane anketi, ana dil (Kürtçe) beyanı",
     "Ulusal: ana dili Kürtçe %14. Orta ve Kuzey bölgeler yalnızca etiketsiz grafikte, sayı okunamadı (boş bırakıldı). Akademik/araştırma merkezi, anket şirketi değil."),
    ("kimlik_yada2015_dogu_toplu.csv",
     "Yeğen, Mesut (Ocak 2015) 'Kürt Seçmenlerin Oy Verme Dinamikleri: Kuzeydoğu-Ortadoğu ve Güneydoğu Anadolu Alt Bölgelerinde...', YADA Vakfı, s.35-36",
     "https://web.archive.org/web/20210624200352/https://yada.org.tr/wp-content/uploads/2013/03/14-K%C3%BCrt-Se%C3%A7menlerin-Oy-Verme-Dinamikleri-Kuzeydo%C4%9Fu-Ortado%C4%9Fu-ve-G%C3%BCneydo%C4%9Fu-Anadolu-Alt-B%C3%B6lgelerinde-Se%C3%A7menlerin-Siyasal-Tercihlerinin-Sosyolojik-Analizi.pdf",
     "2015; saha Ağustos-Ekim 2014", "bölge toplamı (TRA2+TRB+TRC, yalnız kent; 12 il)",
     "seçmen anketi, yüz yüze, N=1.918, ±%2,25 (%95)",
     "İl kırılımı yok. Kırsal nüfus kapsam dışı. Mezhep payları grafikten (63,7/30,5/4,7); metinde 63,8/30,6/4,8. Zazaca anadil payı metinde 'yaklaşık %15'."),
    # ---- CSV üretilmeyen kaynaklar ----
    ("", "KONDA (Eylül 2006) 'Biz Kimiz? Toplumsal Yapı Araştırması' (Milliyet, 19-26 Mart 2007)",
     "https://web.archive.org/web/20170215004933/http://www.konda.com.tr/tr/raporlar/2006_09_KONDA_Toplumsal_Yapi.pdf",
     "2006", "ulusal (bölge kırılımlı etnik tablo yok)",
     "yüz yüze anket N=47.958, 79 il, 18+",
     "elde edildi. Kürt %8,61 + Zaza %0,41 (kimlik); düzeltmeyle 18+ Kürt+Zaza %13,4; çocuklar dahil tahmin %15,68. Alevi %5,02 (Tablo 16; metinde Alevi-Şii %5,73). Alevilerin bölge dağılımı yalnızca metinle: 'üçte biri İstanbul'da, sonra en yoğun Ortadoğu Anadolu ve Akdeniz'; sayısal bölge tablosu yok. konda.com.tr'deki İngilizce PDF bağlantısı 404."),
    ("", "KONDA (2011) Biz Kimiz'10 'Kürt Meselesi'nde Algı ve Beklentiler Araştırması' (saha Temmuz 2010)",
     "https://web.archive.org/web/20201209182707/https://konda.com.tr/wp-content/uploads/2017/02/2011_06_KONDA_Kurt_Meselesinde_Algi_ve_Beklentiler.pdf",
     "2011; veri 2010", "ulusal + 12 bölge (bölge sayıları 2008 tablosunun aynısı)",
     "yüz yüze anket N=10.393, 59 il, 902 mahalle/köy, 18+",
     "elde edildi. 18+: Kürt %13,5, Zaza %1,2 (toplam %14,7); ana dil Kürtçe %12,7, Zazaca %1,4; çocuklar dahil tahmin Kürt+Zaza %18,3. Bölge sayfaları 2006/2008 tablosunu tekrarlar."),
    ("", "Tarhan Erdem (26.04.2013) 'How many Kurds live in Turkey?', Hürriyet Daily News (KONDA verisi)",
     "https://www.hurriyetdailynews.com/how-many-kurds-live-in-turkey-.aspx?pageID=238&nID=45644&NewsCatID=396",
     "2013", "ulusal", "KONDA anketleri + ana dil düzeltmesi",
     "Kürt (Zaza dahil) payı: 2006 %15,7; 2010 %18,3; 2013 başı %17,7 (13,4 milyon). Bölge kırılımı yok."),
    ("", "KONDA (Kasım 2019) 'Türkiye'de Toplumsal Cinsiyet Raporu' (saha 2018); aktaran Murat Yetkin, Gazete Duvar 19.11.2019",
     "https://www.gazeteduvar.com.tr/politika/2019/11/19/murat-yetkin-turkiyede-kac-kurt-kac-sunni-kac-alevi-yasiyor",
     "2019; veri 2018", "ulusal", "yüz yüze anket N=5.793, 36 il, 18+",
     "ikincil aktarım görüldü, birincil rapor görülmedi. Kürt %16, Zaza ~%2, Arap %3; Alevi %5, Sünni-Şafii %13. Bölge kırılımı aktarılmamış."),
    ("", "KONDA 'Türkiye 100 kişi olsaydı' (TR100, interaktif)",
     "https://interaktif.konda.com.tr/turkiye-100-kisi-olsaydi",
     "2021 civarı", "ulusal", "KONDA barometre derlemesi",
     "görülmedi (Wikipedia 'Alevism' dipnotu üzerinden): Alevi %4. Bölge kırılımı bilinmiyor."),
    ("", "KONDA / İHD (2025) 'Kürt Meselesinde Çözüm Algısı Araştırması'",
     "https://www.ihd.org.tr/wp-content/uploads/2025/07/2504_KONDA_IHD_V6-1.pdf",
     "2025", "ulusal örneklem profili", "telefon anketi N=2.620, 12 bölge tabakalı",
     "elde edildi. Örneklem profili: Kürt %19,0 (445), Alevi Müslüman %1,7 (38). Nüfus tahmini olarak sunulmamış; bölge x kimlik çapraz tablosu yok."),
    ("", "Mutlu, Servet (1996) 'Ethnic Kurds in Turkey: A Demographic Study', International Journal of Middle East Studies 28(4): 517-541",
     "https://doi.org/10.1017/S0020743800063819 (Cambridge; JSTOR)",
     "1996; veri 1965, 1990", "il (67/73)",
     "1965 sayımı ana dil verisi + düzeltme + projeksiyon",
     "elle indirilmeli (ücretli). Özgün 1965 ve 1990 il tabloları s.526-541'de (ekler); burada yalnızca Hazama (2003) ortalaması ve Sirkeci (2000)'deki 3 büyükşehir değeri kullanıldı. Ege Üniv. açık arşiv kaydında tam metin yok. DOI Crossref'te doğrulandı."),
    ("", "Mutlu, Servet (1990) 'Population of Turkey by Ethnic Groups and Provinces', New Perspectives on Turkey 4",
     "https://www.cambridge.org/core/journals/new-perspectives-on-turkey/article/population-of-turkey-by-ethnic-groups-and-provinces/87A5981CB9F54D31DCD03C58CC54FCA6",
     "1990", "il", "1965 sayımı tabanlı tahmin",
     "elle indirilmeli; içerik görülmedi."),
    ("", "Dündar, Fuat (1999/2000) Türkiye Nüfus Sayımlarında Azınlıklar, İstanbul: Çiviyazıları, ISBN 975-8086-77-4",
     "", "1999", "il (1927-1965 sayımları)", "sayım ana dil/din tabloları derlemesi",
     "elle bulunmalı (basılı kitap). 1965 il tablosunun birincil kaynağı DİE (1969) '24 Ekim 1965 Genel Nüfus Sayımı: Nüfusun Sosyal ve Ekonomik Nitelikleri' (Yayın No. 568); TÜİK kütüphanesinden doğrulanmadı."),
    ("", "Şahbaz, Oğuz (2024) 'Distribution of Turkey's population by mother tongue according to census data 1927-1965', Mendeley Data, doi:10.17632/rrtrfhcxkn.1",
     "https://data.mendeley.com/datasets/rrtrfhcxkn/1",
     "2024; veri 1927-1965", "ulusal", "sayım derlemesi (Rusça)",
     "yalnız ulusal (12 KB xlsx); il düzeyi yok, indirilmedi."),
    ("", "Hacettepe NEE, Türkiye Nüfus ve Sağlık Araştırması 2018 ana rapor",
     "https://openaccess.hacettepe.edu.tr/handle/11655/23345",
     "2019; veri 2018", "bölge (NUTS-1) olası", "hane anketi, ana dil sorusu",
     "incelenmedi; ana raporda ana dil x bölge tablosu olup olmadığı doğrulanmadı. Mikro veri başvuruyla alınabilir."),
    ("", "MetroPOLL, SAMER, Rawest, Areda",
     "", "", "", "",
     "aramada bu şirketlerin il/bölge düzeyinde kaynağı açık Kürt/Alevi nüfus payı tahmini yayımladığına rastlanmadı (bulunamadı)."),
]


def main():
    if len(sys.argv) != 2:
        sys.exit("kullanım: kimlik_kaynaklar_yaz.py <cikti_dizini>")
    yol = os.path.join(sys.argv[1], "kimlik_kaynaklar.csv")
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(BASLIK)
        w.writerows(SATIRLAR)
    print(f"kimlik_kaynaklar.csv: {len(SATIRLAR)} satır")


if __name__ == "__main__":
    main()
