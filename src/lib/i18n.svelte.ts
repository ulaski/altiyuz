/**
 * Basit TR/EN çeviri katmanı. Anahtarlar Türkçe sözlükten türetilir; İngilizce
 * sözlük aynı anahtarları taşımak zorundadır (tip denetimiyle zorlanır).
 * Metin içinde {ad} biçimindeki yer tutucular `t(anahtar, { ad: … })` ile doldurulur.
 */

const tr = {
  'urun.alt': 'TBMM sandalye projeksiyonu',
  'urun.baslik': 'Seçim anketleri ve milletvekili dağılımı tahmini · Altıyüz',
  'partiler.not': "Oy: yurt içi oy oranı; altında yurt dışı dahil tahmini oy sayısı. Sandalye: meclis grafiğindeki tahmin (bütün simülasyonların ortancasından kurulan, toplamı 600 olan meclis). Küçük rakamlar: olası aralık; anket hatası, bölgesel farklar ve katılım hesaba katılınca simülasyonların 10'da 9'unun düştüğü aralık. Barajın altında: tahminde parti ya da ittifakı %7'nin altında.",
  'harita.lejant': 'Bölgede tahminde önde olan parti · soluk renk = fark az',
  'harita.bolgeSayisi': '{n} bölgede önde · {s} sandalye',
  'meclis.partiler': 'Partilere göre',
  'sim.olceklendi': "Hesapta oranlar korunarak 100'e ölçeklendi.",
  'sim.tamamla': "100'e tamamla",
  'serit.baslik': 'Sandalyeler',
  'serit.cogunluk': '301 = çoğunluk',
  'serit.damgaSim': 'Senin senaryon · projeksiyonla farkları küçük rakamlarla',
  'mod.projeksiyon': 'Projeksiyon',
  'mod.simulasyon': 'Kendi simülasyonun',
  'senaryo.baslik': 'İttifak senaryosu',
  'senaryo.varsayim': 'Bu bir varsayım. Neden böyle düşünüyoruz?',
  'dil.degistir': 'English',
  'paylas': 'Paylaş',
  'paylas.kopyalandi': 'Bağlantı kopyalandı',
  'paylas.elle': 'Bağlantı kopyalanamadı; buradan kopyalayın:',
  'hata.genel': 'Simülasyon çalıştırılamadı: {mesaj}',
  'hata.tekrar': 'Tekrar dene',
  'hata.hesapModulu': 'hesap modülü yüklenemedi. Sayfayı yenilemek genellikle düzeltir.',
  'hata.zamanAsimi': 'hesap çok uzun sürdü.',
  'hata.beklenmedik': 'Beklenmeyen bir hata oluştu.',
  kapat: 'Kapat',
  'sim.oyYok': 'bütün oylar sıfır; en az bir partiye oy ver.',
  'link.gecersiz': 'Açtığın linkteki senaryo geçersizdi; projeksiyonun senaryosu açıldı.',

  'ozet.tarih': '{tarih} · {tur} simülasyon · anket ortalaması',

  'cogunluk.baslik': 'Çoğunluk',
  'cogunluk.ozetKesin': "{Kaynak} {ad} {s} sandalyeyle salt çoğunluğu alıyor; olası aralığın ({alt}–{ust}) tamamı 301'in üstünde.",
  'cogunluk.ozetBasaBas': "{Kaynak} salt çoğunluk başa baş: {ad} {s} sandalye, ama olası aralığı ({alt}–{ust}) 301'in iki yanına uzanıyor.",
  'cogunluk.kaynakProj': 'tahminde',
  'cogunluk.kaynakSim': 'senaryonda',
  'cogunluk.ozetYok': "{Kaynak} hiçbir ittifak salt çoğunluğa ulaşmıyor; en büyüğü {ad}, {s} sandalye (olası aralık {alt}–{ust}, tamamı 301'in altında).",
  'cogunluk.ustunde301': 'Salt çoğunluğun {d} üstünde',
  'cogunluk.ustunde360': "Referandum ve erken seçim çoğunluğunun (360) {d} üstünde",
  'cogunluk.ustunde400': "Referandumsuz anayasa değişikliği çoğunluğunun (400) {d} üstünde",
  'cogunluk.eksik301': 'Salt çoğunluğa {d} eksik',
  'cogunluk.sinirda': 'Tam {e} sınırında',
  'cogunluk.aralikKisa': 'olası aralık {alt}–{ust}',
  'cogunluk.haric': '{p} hariç {n}',
  'cogunluk.aciklama': "Çubuk meclis grafiğindeki sandalyeleri partilere bölünmüş gösterir. 301 salt çoğunluk. 360: anayasa değişikliğini referanduma götürme ve seçimleri yenileme (erken seçim) kararı. 400: anayasa değişikliğini referandumsuz kabul etme (Cumhurbaşkanı yine de referanduma götürebilir). Altındaki gri çizgi olası aralık: anket hatası, bölgesel farklar ve katılım hesaba katılınca {tur} simülasyonun 10'da 9'unun düştüğü aralık.",

  'meclis.baslik': 'Meclis dağılımı',
  'meclis.aciklama': "Her nokta bir sandalye; üstüne gelince ya da dokununca milletvekilinin seçim bölgesi görünür. Sayılar bütün simülasyonların ortancasıdır. Ortancalar toplanınca 600 etmediği için hepsi aynı ölçüde, en çok birkaç sandalye yukarı tamamlanır; bölgelerde oyu yüksek parti daha az sandalye almaz ve her parti, simülasyonlarda ortalama aldığı sandalyeye en yakın tam sayıyı alır. Sayfadaki bütün sandalye sayıları bu tek meclisten gelir.",
  'meclis.ipucuSayi': 'Bu bölgeden {n} vekil · partinin toplamı {toplam}',
  'meclis.cizgi': '{e} sandalye',

  'harita.baslik': 'Seçim bölgeleri',
  'harita.aciklama': 'Renk, tahminde bölgede en çok oyu alan partiyi gösterir (bütün simülasyonlarda bölge oyunun ortancası). Soluk renk, ikinci partiyle farkın az olduğu anlamına gelir.',
  'harita.ara': 'Seçim bölgesi ara',
  'harita.araPlaceholder': 'İl ya da seçim bölgesi ara',
  'harita.araTemizle': 'Aramayı temizle',
  'harita.araBos': 'Eşleşen bölge yok',
  'harita.ipucu': 'Ayrıntı için bir bölgeye dokun. İki parmakla, Ctrl/⌘ + tekerlekle ya da düğmelerle yakınlaştırabilirsin.',
  'harita.yakinlas': 'Yakınlaştır',
  'harita.uzaklas': 'Uzaklaştır',
  'harita.sifirla': 'Tüm Türkiye',
  'harita.ipucuTeker': "Yakınlaştırmak için {tus} tuşuna basılı tutarak kaydır",
  'harita.ipucuDokunma': 'Haritayı iki parmakla kaydır ve yakınlaştır',
  'harita.osm': '© OpenStreetMap katkıda bulunanlar',
  'harita.lejant.kesin': 'açık fark',
  'harita.lejant.belirsiz': 'fark az',

  'bolge.sandalye': '{s} milletvekili',
  'bolge.beklenen': 'Beklenen sandalye',
  'bolge.vekil': 'Sandalye',
  'bolge.ortalama': 'ort. {s}',
  'bolge.oy': 'Oy',
  'bolge.aralik': 'Olası aralık',
  'bolge.kapat': 'Kapat',
  'bolge.beklenenDagilim': 'meclis grafiğindeki dağılım',
  'bolge.oyKisa': 'oy {p}',
  'tema.koyu': 'Koyu temaya geç',
  'tema.acik': 'Açık temaya geç',
  'bolge.2023': '2023 sonucu',
  'bolge.sayfa': 'Bölgenin sayfası: tahmin ve 2023 sonuçları',
  'bolge.secmen': '{s} kayıtlı seçmen ({tarih} tahmini) · beklenen katılım {k}. Oy: bütün simülasyonlarda bölge oy payının ortancası, yanında %90 olası aralığı; sandalye meclis grafiğindeki dağılım, altında simülasyonlardaki ortalaması. Yurt dışı payı dahil.',

  'dhondt.baslik': "D'Hondt hesabı",
  'dhondt.aciklama': "Her partinin oyu 1, 2, 3… ile bölünür; en büyük {s} bölüm sandalye kazanır (kalın). Oylar bütün simülasyonlarda bu bölgedeki oy payının ortancası, yurt dışı payı dahil. Barajı geçemeyen parti yarışa girmez.",
  'dhondt.farkli': 'Son sandalye başa baş: bu oylarla hesap {h} veriyor, meclis grafiğinde {m}. Meclis grafiği bütün simülasyonların ortalamasından kurulur; bu bölgenin son sandalyesi simülasyonlarda iki yana da gidiyor.',
  'dhondt.farkliCok': 'Son {n} sandalye başa baş: bu oylarla hesap {h} veriyor, meclis grafiğinde {m}. Meclis grafiği bütün simülasyonların ortalamasından kurulur; bu bölgenin son sandalyeleri simülasyonlarda iki yana da gidiyor.',
  'dhondt.son': 'Son sandalyeyi kazanan bölüm: {p}, {b}. Kazanamayan en büyük bölüm: {r}, {q}.',
  'dhondt.kilPayi': 'Kıl payı: {o} oy daha alan {p} bir sandalye kazanır, {k} bir sandalye kaybeder.',
  'dhondt.basabas': 'Son sandalye başa baş: {p} arasında gidip geliyor.',
  'dhondt.basabasCok': 'Son {n} sandalye başa baş: {p} arasında gidip geliyor.',
  'dhondt.gereken': 'Bir sandalye daha için',
  'dhondt.barajAlti': 'baraj altı',
  'dhondt.oy': 'Oy',

  'profil.baslik': 'Bölge profili',
  'profil.ozet': 'Yükseköğretim mezunu {u} (Türkiye {ut}) · 55 yaş üstü {y} (Türkiye {yt}) · gelişmişlikte {s}. sırada',
  'profil.aciklama': 'Projeksiyon bu yapıyı iki yerde kullanır: CHP\'de kalan oyun yaş ve eğitime, Anahtar Parti\'nin yaşa göre dağılımında (anket kırılımı, yarım güçle) ve partilerin 2023\'te aday göstermediği bölgelerde. Çubuk bölgeyi, çizgi Türkiye ortalamasını gösterir.',
  'profil.yas': 'Yaş (18 yaş üstü nüfus)',
  'profil.egitim': 'Eğitim (25 yaş üstü nüfus)',
  'profil.yas0': '18–24',
  'profil.yas1': '25–34',
  'profil.yas2': '35–44',
  'profil.yas3': '45–54',
  'profil.yas4': '55+',
  'profil.egitim0': 'İlkokul ve altı',
  'profil.egitim1': 'Ortaokul',
  'profil.egitim2': 'Lise',
  'profil.egitim3': 'Yükseköğretim',
  'profil.turkiye': 'Türkiye {v}',
  'profil.ogrenci': 'Yükseköğretim öğrencisi',
  'profil.emekli': 'Emekli (il geneli)',
  'profil.gocmen': 'Nüfusu başka ilde kayıtlı',
  'profil.sege': 'Gelişmişlik (SEGE)',
  'profil.segeDeger': '87 bölge içinde {s}.',
  'profil.yogunluk': 'Nüfus yoğunluğu',
  'profil.yogunlukDeger': '{v} kişi/km²',
  'profil.benzer': 'Profili en çok benzeyen bölgeler',
  'profil.kaynak': 'Kaynak: {k}. Yıl {y}; oranlar 18 yaş üstü nüfusa göre (eğitim 25 yaş üstü).',

  'kilpayi.baslik': 'Kıl payı bölgeler',
  'kilpayi.aciklama': "Sandalyeleri simülasyonlarda partiler arasında en çok gidip gelen bölgeler. Rakamlar, partinin bütün simülasyonlarda bu bölgede aldığı ortalama sandalye: 1,5 gibi tam sayıdan uzak bir ortalama, o partinin son sandalyeyi bazı simülasyonlarda kazanıp bazılarında kaybettiğini gösterir. Ortanca oylarla yapılan D'Hondt hesabı bölge ayrıntısında.",
  'kilpayi.sandalye': 'sandalye',
  'kilpayi.tumu': 'Tümünü göster ({n})',
  'kilpayi.daha': 'Daha az göster',

  'partiler.baslik': 'Partiler',
  'partiler.parti': 'Parti',
  'partiler.oy': 'Oy',
  'partiler.sandalye': 'Sandalye',
  'partiler.aralik': "Olası aralık",
  'partiler.barajAlti': 'barajın altında',
  'partiler.ittifakla': '{ittifak} ile',
  'partiler.ittifaksiz': 'ittifaksız',
  'partiler.fark': 'Projeksiyona göre',



  'sim.baslik': 'Senaryonu kur',
  'sim.oylar': 'Oy oranları ve ittifaklar',
  'sim.oylarAciklama': 'Yurt içi oy payları. Toplam 100 değilse oranlar korunarak 100\'e tamamlanır.',
  'sim.toplam': 'Toplam %{t}',
  'sim.ittifaklar': 'İttifaklar',
  'sim.ittifaklarAciklama': 'İttifak yalnızca barajda sayılır; sandalyeler partinin kendi oyuyla dağıtılır.',
  'sim.ittifaksiz': 'İttifaksız',
  'sim.yeniIttifak': 'Yeni ittifak',
  'sim.partiEkle': 'Parti ekle',
  'sim.partiEkleAciklama': "Anketlerde ayrı ölçülmeyen partiler; projeksiyonda Diğer içindeler. Eklenen partinin başlangıç oyu Diğer'den alınır. Bölgesel dağılımları tahminidir.",
  'sim.partiCikar': '{parti} simülasyondan çıkar',
  'sim.baraj': 'Ülke barajı',
  'sim.barajDeger': '%{b}',
  'sim.katilim': 'Katılım (yurt içi)',
  'sim.katilimAciklama': 'Yurt içinde {s} kayıtlı seçmen ({tarih} tahmini). Varsayılan, her bölgenin 2023 katılımı; değiştirince bölgeler arası fark korunur.',
  'sim.katilim2023': '2023 düzeyi',
  'sim.sapma': 'Tarihsel anket sapmasını uygula',
  'sim.sapmaAciklama': "Açıkken {kaybeden} 2 puan kaybeder, bu puan {kazananlar} arasında paylaştırılır. Son dört seçimde anketler bu yönde yanıldı. Resmî projeksiyonda kullanılmaz.",
  'sim.sifirla': 'Projeksiyona dön',
  'sim.anlik': 'Sandalyeler anında, olası aralıklar birkaç yüz milisaniyede güncellenir.',
  'sim.karsilastir': 'Projeksiyonla karşılaştır',
  'sim.projeksiyon': 'Projeksiyon',
  'sim.senin': 'Senin senaryon',

  'gecmis.baslik': 'Tahminin geçmişi',
  'gecmis.aciklama': 'Her yeni anket ortalamasıyla resmî tahminin kaydı, seçili senaryo için. Çizgiler o gün şeritte gösterilen sandalye sayıları; gölge, seçili bloğun %90 olası aralığı. Kesikli dikey çizgi: model sürümü değişti. Kayıtlar sonradan değiştirilmez.',
  'gecmis.bos': 'Kayıt {tarih} anket ortalamasıyla başladı; yeni anketler geldikçe çizelge oluşacak.',
  'gecmis.yukleniyor': 'Geçmiş yükleniyor…',
  'gecmis.hata': 'Geçmiş yüklenemedi.',
  'gecmis.gun': '{tarih} anket ortalaması · model {surum}',
  'gecmis.partiler': 'Partiler',
  'gecmis.tablo': 'Tablo olarak',
  'gecmis.tarihSutun': 'Anket tarihi',
  'gecmis.surumSutun': 'Model',
  'gecmis.cizelge': 'Seçili senaryoda blok sandalyelerinin zaman içindeki seyri. Ok tuşlarıyla günler arasında gezinilir.',
  'gecmis.bantSec': 'Aralığını göster: {ad}',
  'gecmis.surumler': 'Model sürümleri',
  'gecmis.neden': 'Neden:',
  'gecmis.etki': 'Etkisi ({tarih} anket ortalamasıyla):',
  'gecmis.etkiFarkli': 'Etkisi ({once} ve {sonra} anket ortalamaları arasında; anket değişimi de içinde):',
  'gecmis.etkiIlk': 'İlk sürüm.',
  'gecmis.etkiYok': 'Blok sandalyeleri değişmedi.',
  'gecmis.etkiKayitYok': 'Henüz kayıt yok.',
  'gecmis.guncel': 'güncel',
  'yontem.surum': 'Model {surum}. Sürüm notları ve tahminin geçmişi',
  'yontem.kaynak': 'Kaynak kodu',
  'yontem.lisans': 'AGPL-3.0 lisanslı',
  'yontem.baslik': 'Yöntem ve varsayımlar',
  'varsayim.baslik': 'Varsayımlarımız',
  'varsayim.giris': 'Bugünkü bilgimizle böyle olacağını düşünüyoruz; modeli bu yüzden böyle kurduk. Her birinin neden seçildiği ve değişirse sonucu nasıl etkilediği aşağıda. Gelişmelere göre güncellenir.',
  'varsayim.grup.ittifak': 'İttifaklar',
  'varsayim.grup.cografya': 'Oyların bölgelere dağılımı',
  'varsayim.grup.belirsizlik': 'Belirsizlik',
  'varsayim.grup.kural': 'Kurallar ve veri',
  'varsayim.neden': 'Neden:',
  'varsayim.etki': 'Değişirse:',
  'varsayim.guncelleme': 'Varsayımların son güncellemesi: {tarih}. Etki rakamları o tarihteki anket ortalamasıyla, merkez hesaptan.',
  'yontem.metin': 'Ulusal oy oranları anket ortalamasından gelir: her anket şirketin 2023 isabeti ve örneklem büyüklüğüyle ağırlıklandırılır, şirketlerin sistematik sapması düzeltilir. Bu oranlar 2023 seçim bölgesi sonuçlarından (YSK kesin sonuçları) geçiş modeliyle 87 bölgeye indirilir. CHP\'de kalan oyun bölgelere dağılımında bölgenin yaş ve eğitim yapısı, Anahtar Parti\'ninkinde yaş yapısı (anket kırılımları, yarım güçle), 2023\'te aday gösterilmeyen bölgelerde bölge profili de kullanılır. Her bölgenin oyu kayıtlı seçmen × katılım × geçerli oy oranıyla hesaplanır: seçmen 7 Mayıs 2028 için tahmin, katılım 2023 bölge katılımı. Yurt dışı oyları kanundaki gibi bölgelere eklenir; sandalyeler YSK\'nın 2026 dağılımına göre D\'Hondt ve %7 baraj kuralıyla dağıtılır. Anket hatası, bölgesel sapmalar ve katılım Monte Carlo ile simüle edilir (projeksiyonda 5.000, simülasyonda 3.000 tur). İttifaklar iki senaryo olarak hesaplanır (üstteki seçici); ittifak yalnızca barajı etkiler, partilerin oyunu değiştirmez. İttifaklar ve yeni partilere dair varsayımlar geçicidir ve gelişmelere göre güncellenir.',
  'yontem.ayrinti': 'Yöntemin ayrıntısı',

  'anket.baslik': 'Anket eğilimi',
  'anket.aciklama': '{sirket} şirketin {anket} anketinin ağırlıklı ortalaması, {kirilma} sonrası. Üstte büyük partiler, altta öbürleri; bir puan iki grafikte aynı boyda. Bir partiye (sağdaki adına ya da alttaki düğmesine) dokununca o partinin anketleri ve belirsizlik bandı görünür.',
  'anket.partiSec': 'Partinin anketlerini göster',
  'anket.ozet': '{tarih} anket ortalaması: {degerler}',
  'anket.not': 'Kesikli çizgi: %7 baraj. Ağırlık: şirketin 2023 isabeti, örneklem büyüklüğü ve aynı şirketin anket sayısı. Bant: %90 aralık (±1,645 standart sapma). Ok: grafiğin dışında kalan anket.',
  'son.baslik': 'Son anketler',
  'son.aciklama': 'Ortalamaya giren anketler, yeniden eskiye. Şirket adı yayına bağlanır.',
  'son.sirket': 'Şirket',
  'son.orneklem': '{n} kişi',
  'son.tumu': 'Tümünü göster ({n})',
  'son.daha': 'Daha az göster',
  'son.sayfa': 'Bütün anketler ve ortalama tek sayfada',
  'ev.baslik': 'Şirket ev etkileri',
  'ev.ozet': '{n} şirket',
  'ev.aciklama': 'Her şirketin bir partiyi, tüm şirketlerin ağırlıklı ortalamasına göre sistematik olarak kaç puan yüksek (+) ya da düşük (−) ölçtüğü. Ortalama hesaplanırken anketler bu farka göre düzeltilir; az anketi olan şirketin etkisi sıfıra doğru çekilir.',
  'ev.anket': 'Anket',
  'ev.agirlik': 'Ağırlık',
  'ev.puansiz': '2023 isabeti ölçülemedi; ortalamanın altında varsayılan ağırlık.',


} as const

export type Anahtar = keyof typeof tr

const en: Record<Anahtar, string> = {
  'urun.alt': 'Turkish parliament seat projection',
  'urun.baslik': 'Turkey election polls and parliament seat projection · Altıyüz',
  'partiler.not': 'Vote: domestic share; below it, the estimated number of votes including overseas. Seats: the forecast shown in the parliament chart (built from the medians of all simulations, summing to 600). Small numbers: likely range, where 9 in 10 simulations land once polling error, regional swings and turnout are accounted for. Below threshold: the party or its alliance is under 7% in the forecast.',
  'harita.lejant': 'Party ahead in each district in the forecast · paler = narrow lead',
  'harita.bolgeSayisi': 'ahead in {n} districts · {s} seats',
  'meclis.partiler': 'By party',
  'sim.olceklendi': 'Scaled proportionally to 100 for the calculation.',
  'sim.tamamla': 'Make it 100',
  'serit.baslik': 'Seats',
  'serit.cogunluk': '301 = majority',
  'serit.damgaSim': 'Your scenario · differences from the forecast in small numbers',
  'mod.projeksiyon': 'Projection',
  'mod.simulasyon': 'Your simulation',
  'senaryo.baslik': 'Alliance scenario',
  'senaryo.varsayim': 'This is an assumption. Why do we think so?',
  'dil.degistir': 'Türkçe',
  'paylas': 'Share',
  'paylas.kopyalandi': 'Link copied',
  'paylas.elle': 'Could not copy the link; copy it from here:',
  'hata.genel': 'The simulation could not run: {mesaj}',
  'hata.tekrar': 'Try again',
  'hata.hesapModulu': 'the calculation module failed to load. Reloading the page usually fixes it.',
  'hata.zamanAsimi': 'the calculation took too long.',
  'hata.beklenmedik': 'Something went wrong.',
  kapat: 'Close',
  'sim.oyYok': 'all vote shares are zero; give at least one party a share.',
  'link.gecersiz': 'The scenario in the link you opened was invalid; the projection scenario is shown instead.',

  'ozet.tarih': '{tarih} · {tur} simulations · poll average',

  'cogunluk.baslik': 'Majority',
  'cogunluk.ozetKesin': '{ad} wins a majority {kaynak} with {s} seats; the whole likely range ({alt}–{ust}) is above 301.',
  'cogunluk.ozetBasaBas': 'A majority is a toss-up {kaynak}: {ad} has {s} seats, but its likely range ({alt}–{ust}) spans both sides of 301.',
  'cogunluk.kaynakProj': 'in the forecast',
  'cogunluk.kaynakSim': 'in your scenario',
  'cogunluk.ozetYok': 'No alliance reaches a majority {kaynak}; the largest is {ad} with {s} seats (likely range {alt}–{ust}, all below 301).',
  'cogunluk.ustunde301': '{d} above a majority',
  'cogunluk.ustunde360': '{d} above the referendum and early-election threshold (360)',
  'cogunluk.ustunde400': '{d} above the threshold for amending the constitution without a referendum (400)',
  'cogunluk.eksik301': '{d} short of a majority',
  'cogunluk.sinirda': 'Exactly at {e}',
  'cogunluk.aralikKisa': 'likely range {alt}–{ust}',
  'cogunluk.haric': '{n} without {p}',
  'cogunluk.aciklama': 'The bar shows the seats in the parliament chart, split by party. 301 is a majority. 360: can put a constitutional amendment to a referendum and call an early election. 400: can pass an amendment without a referendum (the President may still put it to one). The grey line below is the likely range: where 9 in 10 of {tur} simulations land once polling error, regional swings and turnout are accounted for.',

  'meclis.baslik': 'Parliament',
  'meclis.aciklama': "Each dot is a seat; hover or tap to see the MP's electoral district. Numbers are the medians of all simulations. Medians do not add up to 600, so all are topped up by the same amount, at most a few seats; within a district a party with more votes never gets fewer seats, and each party gets the whole number closest to its average seats across simulations. Every seat count on the page comes from this one parliament.",
  'meclis.ipucuSayi': '{n} from this district · {toplam} in total',
  'meclis.cizgi': '{e} seats',

  'harita.baslik': 'Electoral districts',
  'harita.aciklama': 'Colour shows the party with the most votes in each district in the forecast (median across all simulations). Paler colour means a narrow lead over the second party.',
  'harita.ara': 'Search districts',
  'harita.araPlaceholder': 'Search a province or district',
  'harita.araTemizle': 'Clear search',
  'harita.araBos': 'No matching district',
  'harita.ipucu': 'Tap a district for details. Zoom with two fingers, Ctrl/⌘ + scroll, or the buttons.',
  'harita.yakinlas': 'Zoom in',
  'harita.uzaklas': 'Zoom out',
  'harita.sifirla': 'Whole country',
  'harita.ipucuTeker': "Hold {tus} while scrolling to zoom",
  'harita.ipucuDokunma': 'Use two fingers to move and zoom the map',
  'harita.osm': '© OpenStreetMap contributors',
  'harita.lejant.kesin': 'wide lead',
  'harita.lejant.belirsiz': 'narrow lead',

  'bolge.sandalye': '{s} seats',
  'bolge.beklenen': 'Expected seats',
  'bolge.vekil': 'Seats',
  'bolge.ortalama': 'avg. {s}',
  'bolge.oy': 'Vote',
  'bolge.aralik': 'Likely range',
  'bolge.kapat': 'Close',
  'bolge.beklenenDagilim': 'as in the parliament chart',
  'bolge.oyKisa': 'vote {p}',
  'tema.koyu': 'Switch to dark theme',
  'tema.acik': 'Switch to light theme',
  'bolge.2023': '2023 result',
  'bolge.sayfa': 'District page (in Turkish): forecast and 2023 results',
  'bolge.secmen': '{s} registered voters ({tarih} estimate) · expected turnout {k}. Vote: the median of the district vote share across all simulations, with its 90% likely range; seats as in the parliament chart, with the simulation average below. Overseas share included.',

  'dhondt.baslik': 'D\'Hondt calculation',
  'dhondt.aciklama': 'Each party\'s vote is divided by 1, 2, 3…; the largest {s} quotients win seats (bold). Votes are the median of this district\'s vote share across all simulations, overseas share included. Parties below the threshold are excluded.',
  'dhondt.farkli': 'Last seat too close to call: these votes give {h}, the parliament chart shows {m}. The chart is built from the average of all simulations; this district\'s last seat goes either way across simulations.',
  'dhondt.farkliCok': 'Last {n} seats too close to call: these votes give {h}, the parliament chart shows {m}. The chart is built from the average of all simulations; this district\'s last seats go either way across simulations.',
  'dhondt.son': 'Lowest winning quotient: {p}, {b}. Highest losing quotient: {r}, {q}.',
  'dhondt.kilPayi': 'Closest seat: with {o} more votes, {p} gains a seat and {k} loses one.',
  'dhondt.basabas': 'Last seat too close to call: it goes either way between {p}.',
  'dhondt.basabasCok': 'Last {n} seats too close to call: they go either way between {p}.',
  'dhondt.gereken': 'For one more seat',
  'dhondt.barajAlti': 'below threshold',
  'dhondt.oy': 'Votes',

  'profil.baslik': 'District profile',
  'profil.ozet': 'University graduates {u} (Türkiye {ut}) · aged 55+ {y} (Türkiye {yt}) · ranked {s} for development',
  'profil.aciklama': 'The projection uses this profile in two places: the age and education pattern of the remaining CHP vote and the age pattern of the Anahtar Party (poll crosstabs, at half strength), and districts where a party ran no candidates in 2023. Bars show the district, lines the national average.',
  'profil.yas': 'Age (population 18+)',
  'profil.egitim': 'Education (population 25+)',
  'profil.yas0': '18–24',
  'profil.yas1': '25–34',
  'profil.yas2': '35–44',
  'profil.yas3': '45–54',
  'profil.yas4': '55+',
  'profil.egitim0': 'Primary or less',
  'profil.egitim1': 'Lower secondary',
  'profil.egitim2': 'Upper secondary',
  'profil.egitim3': 'University',
  'profil.turkiye': 'Türkiye {v}',
  'profil.ogrenci': 'University students',
  'profil.emekli': 'Pensioners (province)',
  'profil.gocmen': 'Registered in another province',
  'profil.sege': 'Development (SEGE)',
  'profil.segeDeger': '{s} of 87 districts',
  'profil.yogunluk': 'Population density',
  'profil.yogunlukDeger': '{v} per km²',
  'profil.benzer': 'Most similar districts',
  'profil.kaynak': 'Source: {k}. Year {y}; shares of the population aged 18+ (education 25+).',

  'kilpayi.baslik': 'Closest seats',
  'kilpayi.aciklama': 'Districts whose seats swing most between parties across simulations. Numbers are each party\'s average seats in the district across all simulations: an average far from a whole number, such as 1.5, means the last seat can go either way. The D\'Hondt calculation on median votes is in the district details.',
  'kilpayi.sandalye': 'seats',
  'kilpayi.tumu': 'Show all ({n})',
  'kilpayi.daha': 'Show fewer',

  'partiler.baslik': 'Parties',
  'partiler.parti': 'Party',
  'partiler.oy': 'Vote',
  'partiler.sandalye': 'Seats',
  'partiler.aralik': "Likely range",
  'partiler.barajAlti': 'below threshold',
  'partiler.ittifakla': 'with {ittifak}',
  'partiler.ittifaksiz': 'no alliance',
  'partiler.fark': 'vs projection',



  'sim.baslik': 'Build your scenario',
  'sim.oylar': 'Vote shares and alliances',
  'sim.oylarAciklama': 'Domestic vote shares. If they do not add up to 100 they are scaled proportionally.',
  'sim.toplam': 'Total {t}%',
  'sim.ittifaklar': 'Alliances',
  'sim.ittifaklarAciklama': 'Alliances only count for the threshold; seats go by each party\'s own vote.',
  'sim.ittifaksiz': 'No alliance',
  'sim.yeniIttifak': 'New alliance',
  'sim.partiEkle': 'Add a party',
  'sim.partiEkleAciklama': 'Parties not measured separately in polls; in the projection they are part of Other. An added party takes its starting share from Other. Their regional spread is estimated.',
  'sim.partiCikar': 'Remove {parti} from the simulation',
  'sim.baraj': 'National threshold',
  'sim.barajDeger': '{b}%',
  'sim.katilim': 'Turnout (domestic)',
  'sim.katilimAciklama': '{s} registered voters in Turkey ({tarih} estimate). By default each district keeps its 2023 turnout; when changed, differences between districts are preserved.',
  'sim.katilim2023': '2023 level',
  'sim.sapma': 'Apply historical polling bias',
  'sim.sapmaAciklama': "When on, {kaybeden} loses 2 points, shared among {kazananlar}. Polls erred in this direction in the last four elections. Not used in the official projection.",
  'sim.sifirla': 'Reset to projection',
  'sim.anlik': 'Seats update instantly; likely ranges follow within a few hundred milliseconds.',
  'sim.karsilastir': 'Compare with projection',
  'sim.projeksiyon': 'Projection',
  'sim.senin': 'Your scenario',

  'gecmis.baslik': 'Forecast history',
  'gecmis.aciklama': 'The official forecast recorded with each new poll average, for the selected scenario. Lines are the seat counts shown in the bar that day; the shading is the 90% likely range of the selected bloc. Dashed vertical line: the model version changed. Records are never altered afterwards.',
  'gecmis.bos': 'Records began with the poll average of {tarih}; the chart will build up as new polls arrive.',
  'gecmis.yukleniyor': 'Loading history…',
  'gecmis.hata': 'Could not load the history.',
  'gecmis.gun': 'Poll average of {tarih} · model {surum}',
  'gecmis.partiler': 'Parties',
  'gecmis.tablo': 'As a table',
  'gecmis.tarihSutun': 'Poll date',
  'gecmis.surumSutun': 'Model',
  'gecmis.cizelge': 'Bloc seats over time in the selected scenario. Use the arrow keys to move between days.',
  'gecmis.bantSec': 'Show range: {ad}',
  'gecmis.surumler': 'Model versions',
  'gecmis.neden': 'Why:',
  'gecmis.etki': 'Effect (with the poll average of {tarih}):',
  'gecmis.etkiFarkli': 'Effect (between the poll averages of {once} and {sonra}; includes poll changes):',
  'gecmis.etkiIlk': 'First version.',
  'gecmis.etkiYok': 'Bloc seats did not change.',
  'gecmis.etkiKayitYok': 'No records yet.',
  'gecmis.guncel': 'current',
  'yontem.surum': 'Model {surum}. Version notes and forecast history',
  'yontem.kaynak': 'Source code',
  'yontem.lisans': 'licensed under AGPL-3.0',
  'yontem.baslik': 'Method and assumptions',
  'varsayim.baslik': 'Our assumptions',
  'varsayim.giris': 'This is how we think things will go, given what we know today, and why the model is built this way. Each item explains the reasoning and what changes if the assumption is wrong. Updated as events unfold.',
  'varsayim.grup.ittifak': 'Alliances',
  'varsayim.grup.cografya': 'Where the votes are',
  'varsayim.grup.belirsizlik': 'Uncertainty',
  'varsayim.grup.kural': 'Rules and data',
  'varsayim.neden': 'Why:',
  'varsayim.etki': 'If it changes:',
  'varsayim.guncelleme': 'Assumptions last updated: {tarih}. Impact figures use that day\'s poll average and the central estimate.',
  'yontem.metin': 'National vote shares come from the poll average: each poll is weighted by the pollster\'s 2023 accuracy and sample size, and systematic pollster bias is corrected. These shares are distributed to the 87 districts with a transition model built on official 2023 district results. Districts\' age and education profiles also shape the distribution of the remaining CHP vote, and age profiles that of the Anahtar Party (poll crosstabs, at half strength); district profiles are also used where a party ran no candidates in 2023. Each district\'s vote is registered voters × turnout × valid-vote rate: voters are estimated for 7 May 2028, turnout is the district\'s 2023 turnout. Overseas votes are added to districts as the law prescribes; seats follow the 2026 apportionment of the Supreme Election Council and are allocated with D\'Hondt and the 7% threshold. Polling error, regional swings and turnout are simulated with Monte Carlo (5,000 runs for the projection, 3,000 for your own simulation). Alliances are computed as two scenarios (selector at the top); an alliance only affects the threshold, not the parties\' votes. Assumptions about alliances and new parties are provisional and will be updated.',
  'yontem.ayrinti': 'Method details',

  'anket.baslik': 'Polling trend',
  'anket.aciklama': 'Weighted average of {anket} polls from {sirket} pollsters since {kirilma}. Large parties on top, the rest below; one point is the same height in both. Tap a party (its name on the right or its button below) to see its polls and uncertainty band.',
  'anket.partiSec': 'Show a party\'s polls',
  'anket.ozet': 'Poll average on {tarih}: {degerler}',
  'anket.not': 'Dashed line: 7% threshold. Weights: pollster accuracy in 2023, sample size and number of polls from the same pollster. Band: 90% range (±1.645 standard deviations). Arrow: a poll outside the chart range.',
  'son.baslik': 'Latest polls',
  'son.aciklama': 'Polls in the average, newest first. Pollster names link to the publication.',
  'son.sirket': 'Pollster',
  'son.orneklem': 'n = {n}',
  'son.tumu': 'Show all ({n})',
  'son.daha': 'Show fewer',
  'son.sayfa': 'All polls and the average on one page (in Turkish)',
  'ev.baslik': 'House effects',
  'ev.ozet': '{n} pollsters',
  'ev.aciklama': 'How many points each pollster systematically measures a party above (+) or below (−) the weighted average of all pollsters. Polls are corrected by this amount in the average; pollsters with few polls are pulled toward zero.',
  'ev.anket': 'Polls',
  'ev.agirlik': 'Weight',
  'ev.puansiz': 'No 2023 accuracy record; a below-average default weight applies.',


}

export type Dil = 'tr' | 'en'
const sozlukler: Record<Dil, Record<Anahtar, string>> = { tr, en }

class Ceviri {
  dil = $state<Dil>('tr')

  t = (anahtar: Anahtar, degerler?: Record<string, string | number>): string => {
    let s = sozlukler[this.dil][anahtar] ?? anahtar
    if (degerler) for (const [k, v] of Object.entries(degerler)) s = s.replaceAll(`{${k}}`, String(v))
    return s
  }

  /** Yüzde: 0,543 → "54" (işaret metinde). Ondalık ayırıcı dile göre. */
  yuzde = (oran: number, basamak = 0): string => {
    const v = oran * 100
    if (basamak === 0) {
      if (v > 0 && v < 1) return '<1'
      if (v < 100 && v > 99) return '>99'
    }
    return v.toLocaleString(this.dil === 'tr' ? 'tr-TR' : 'en-GB', {
      minimumFractionDigits: basamak,
      maximumFractionDigits: basamak,
    })
  }

  /** "%54" ya da "54%" */
  yuzdeEtiket = (oran: number, basamak = 0): string => {
    const v = this.yuzde(oran, basamak)
    const isaret = v[0] === '<' || v[0] === '>' ? v[0] : ''
    const sayi = isaret ? v.slice(1) : v
    return this.dil === 'tr' ? `${isaret}%${sayi}` : `${isaret}${sayi}%`
  }

  sayi = (v: number, basamak = 0): string =>
    v.toLocaleString(this.dil === 'tr' ? 'tr-TR' : 'en-GB', {
      minimumFractionDigits: basamak,
      maximumFractionDigits: basamak,
    })

  /** Oy sayısı: 17.312.000 → "17,3 milyon", 412.345 → "412 bin" (kisa: "17,3 mn"); 1.000'in altı tam sayı */
  oy = (v: number, kisa = false): string => {
    const a = Math.abs(v)
    const tr = this.dil === 'tr'
    if (a >= 1e6) return `${this.sayi(v / 1e6, 1)}${tr ? (kisa ? ' mn' : ' milyon') : kisa ? 'M' : ' million'}`
    if (a >= 1e4) return `${this.sayi(v / 1e3, 0)}${tr ? ' bin' : 'k'}`
    return this.sayi(Math.round(v))
  }

  /** Liste: ["AK Parti", "ZP"] → "AK Parti ve ZP" / "AK Parti and ZP" */
  liste = (ogeler: string[]): string =>
    new Intl.ListFormat(this.dil === 'tr' ? 'tr-TR' : 'en-GB', { type: 'conjunction' }).format(ogeler)

  tarih = (iso: string): string =>
    new Date(iso).toLocaleDateString(this.dil === 'tr' ? 'tr-TR' : 'en-GB', {
      day: 'numeric',
      month: 'long',
      year: 'numeric',
    })
}

export const ceviri = new Ceviri()
export const t = ceviri.t
