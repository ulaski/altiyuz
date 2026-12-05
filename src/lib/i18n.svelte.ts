/**
 * Basit TR/EN çeviri katmanı. Anahtarlar Türkçe sözlükten türetilir; İngilizce
 * sözlük aynı anahtarları taşımak zorundadır (tip denetimiyle zorlanır).
 * Metin içinde {ad} biçimindeki yer tutucular `t(anahtar, { ad: … })` ile doldurulur.
 */

const tr = {
  'urun.alt': 'TBMM sandalye projeksiyonu',
  'ozet.guncelleniyor': 'güncelleniyor…',
  'ozet.projeksiyonda': 'Projeksiyonda %{p}',
  'urun.baslik': 'Altıyüz · TBMM sandalye projeksiyonu',
  'partiler.not': "Sandalye: ortanca tahmin. Küçük rakamlar: 10 simülasyondan 9'unda sonucun düştüğü aralık. Barajı geçme: simülasyonların yüzde kaçında barajı geçtiği.",
  'harita.lejant': 'Bölgede önde olan parti · soluk renk = belirsiz',
  'harita.bolgeSayisi': '{n} bölge',
  'meclis.partiler': 'Partilere göre',
  'sim.olceklendi': "Hesapta oranlar korunarak 100'e ölçeklendi.",
  'sim.tamamla': "100'e tamamla",
  'serit.baslik': 'Sandalyeler',
  'serit.cogunluk': '301 = çoğunluk',
  'mod.projeksiyon': 'Projeksiyon',
  'mod.simulasyon': 'Kendi simülasyonun',
  'dil.degistir': 'English',
  'paylas': 'Paylaş',
  'paylas.kopyalandi': 'Bağlantı kopyalandı',
  'yukleniyor': 'Hesaplanıyor…',
  'hata.genel': 'Simülasyon çalıştırılamadı: {mesaj}',
  'hata.tekrar': 'Tekrar dene',

  'ozet.tarih': '{tarih} · {tur} simülasyon · anket ortalaması',
  'ozet.simTarih': 'Senin senaryon · {tur} simülasyon',
  'ozet.cogunluk': '{ittifak} salt çoğunluğu %{p} ihtimalle alıyor',
  'ozet.cogunlukYok': 'Hiçbir ittifak salt çoğunluğa ulaşamıyor',
  'ozet.kimseYok': 'Hiçbir ittifakın çoğunluk alamama ihtimali %{p}',
  'ozet.belirleyen': "Sonucu en çok belirleyen soru: {parti} barajı geçecek mi?",

  'cogunluk.baslik': 'Çoğunluk olasılıkları',
  'cogunluk.301': 'Salt çoğunluk',
  'cogunluk.360': 'Referanduma götürme',
  'cogunluk.400': 'Anayasayı doğrudan değiştirme',
  'cogunluk.medyan': "ortanca {s} sandalye",
  'cogunluk.aralik': "10 simülasyondan 9'unda {alt}–{ust}",

  'meclis.baslik': 'Meclis dağılımı',
  'meclis.aciklama': "Her nokta bir sandalye; üstüne gelince ya da dokununca milletvekilinin seçim bölgesi görünür. Gösterilen, tahmine en yakın tek simülasyon; toplamı her zaman 600.",
  'meclis.ipucuSayi': 'Bu bölgeden {n} vekil · partinin toplamı {toplam}',
  'meclis.cizgi': '{e} sandalye',

  'harita.baslik': 'Seçim bölgeleri',
  'harita.aciklama': 'Renk, bölgede birinci gelme ihtimali en yüksek partiyi gösterir. Soluk renk, birinciliğin belirsiz olduğu anlamına gelir.',
  'harita.ara': 'Seçim bölgesi ara',
  'harita.araPlaceholder': 'İl ya da seçim bölgesi ara',
  'harita.araTemizle': 'Aramayı temizle',
  'harita.araBos': 'Eşleşen bölge yok',
  'harita.ipucu': 'Ayrıntı için bir bölgeye dokun. İki parmakla, Ctrl/⌘ + tekerlekle ya da düğmelerle yakınlaştırabilirsin.',
  'harita.yakinlas': 'Yakınlaştır',
  'harita.uzaklas': 'Uzaklaştır',
  'harita.sifirla': 'Tüm Türkiye',
  'harita.ipucuTeker': "Yakınlaştırmak için {tus} tuşuna basılı tutarak kaydır",
  'harita.osm': '© OpenStreetMap katkıda bulunanlar',
  'harita.lejant.kesin': 'kesin önde',
  'harita.lejant.belirsiz': 'belirsiz',

  'bolge.sandalye': '{s} milletvekili',
  'bolge.birincilik': 'Birincilik ihtimali',
  'bolge.beklenen': 'Beklenen sandalye',
  'bolge.oy': 'Tahmini oy',
  'bolge.kapat': 'Kapat',
  'bolge.beklenenDagilim': 'beklenen dağılım',
  'bolge.birinciKisa': 'birincilik {p}',
  'tema.koyu': 'Koyu temaya geç',
  'tema.acik': 'Açık temaya geç',
  'bolge.2023': '2023 sonucu',

  'partiler.baslik': 'Partiler',
  'partiler.parti': 'Parti',
  'partiler.oy': 'Oy',
  'partiler.sandalye': 'Sandalye',
  'partiler.aralik': "Olası aralık",
  'partiler.baraj': "Barajı geçme",
  'partiler.barajAlti': 'barajın altında',
  'partiler.ittifakla': '{ittifak} ile',
  'partiler.ittifaksiz': 'ittifaksız',
  'partiler.fark': 'Projeksiyona göre',

  'dagilim.baslik': '{ittifak} sandalye dağılımı',
  'dagilim.aciklama': '{tur} simülasyonda {ittifak} kaç sandalye aldı. Çizginin sağı salt çoğunluk.',

  'kosul.baslik': 'Baraj belirsizliği',
  'kosul.aciklama': 'Barajı geçip geçmeyeceği belirsiz partiler sonucu nasıl değiştiriyor:',
  'kosul.gecme': '{parti} barajı %{p} ihtimalle geçiyor.',
  'kosul.gecerse': 'Geçerse',
  'kosul.gecmezse': 'Geçemezse',
  'kosul.satir': '{ittifak} çoğunluk ihtimali',
  'kosul.yok': 'Şu an barajın eşiğinde parti yok.',

  'sim.baslik': 'Senaryonu kur',
  'sim.oylar': 'Oy oranları ve ittifaklar',
  'sim.oylarAciklama': 'Yurt içi oy payları. Toplam 100 değilse oranlar korunarak 100\'e tamamlanır.',
  'sim.toplam': 'Toplam %{t}',
  'sim.ittifaklar': 'İttifaklar',
  'sim.ittifaklarAciklama': 'İttifak yalnızca barajda sayılır; sandalyeler partinin kendi oyuyla dağıtılır.',
  'sim.ittifaksiz': 'İttifaksız',
  'sim.yeniIttifak': 'Yeni ittifak',
  'sim.baraj': 'Ülke barajı',
  'sim.barajDeger': '%{b}',
  'sim.sapma': 'Tarihsel anket sapmasını uygula',
  'sim.sapmaAciklama': "Açıkken {kaybeden} 2 puan kaybeder, bu puan {kazananlar} arasında paylaştırılır. Son dört seçimde anketler bu yönde yanıldı. Resmî projeksiyonda kullanılmaz.",
  'sim.sifirla': 'Projeksiyona dön',
  'sim.anlik': 'Sandalyeler anında, olasılıklar birkaç yüz milisaniyede güncellenir.',
  'sim.karsilastir': 'Projeksiyonla karşılaştır',
  'sim.projeksiyon': 'Projeksiyon',
  'sim.senin': 'Senin senaryon',

  'yontem.baslik': 'Yöntem ve varsayımlar',
  'yontem.metin': 'Ulusal oy oranları anket ortalamasından gelir: her anket şirketin 2023 isabeti ve örneklem büyüklüğüyle ağırlıklandırılır, şirketlerin sistematik sapması düzeltilir. Bu oranlar 2023 seçim bölgesi sonuçlarından geçiş modeliyle 87 bölgeye indirilir, D\'Hondt ve %7 baraj kuralıyla sandalyeye çevrilir. Anket hatası ve bölgesel sapmalar 5.000 Monte Carlo turuyla simüle edilir. İttifaklar ve yeni partilere dair varsayımlar geçicidir ve gelişmelere göre güncellenir.',
  'yontem.ayrinti': 'Yöntemin ayrıntısı',

  'anket.baslik': 'Anket eğilimi',
  'anket.aciklama': '{sirket} şirketin {anket} anketinin ağırlıklı ortalaması, {kirilma} sonrası. Bir partiyi seçince anketleri ve belirsizlik bandı görünür.',
  'anket.odakla': 'Grafikte öne çıkarılacak parti',
  'anket.baraj': '%7 baraj',
  'anket.ozet': '{tarih} anket ortalaması: {degerler}',
  'anket.not': 'Ağırlık: şirketin 2023 isabeti, örneklem büyüklüğü ve aynı şirketin anket sayısı. Bant: ±1 standart sapma.',
  'son.baslik': 'Son anketler',
  'son.aciklama': 'Ortalamaya giren anketler, yeniden eskiye. Şirket adı yayına bağlanır.',
  'son.sirket': 'Şirket',
  'son.orneklem': '{n} kişi',
  'son.tumu': 'Tümünü göster ({n})',
  'son.daha': 'Daha az göster',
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
  'ozet.guncelleniyor': 'updating…',
  'ozet.projeksiyonda': '{p}% in the projection',
  'urun.baslik': 'Altıyüz · Turkish parliament seat projection',
  'partiler.not': 'Seats: median forecast. Small numbers: the range the result falls in for 9 of 10 simulations. Clears threshold: share of simulations where the party clears the threshold.',
  'harita.lejant': 'Party leading in each district · paler = uncertain',
  'harita.bolgeSayisi': '{n} districts',
  'meclis.partiler': 'By party',
  'sim.olceklendi': 'Scaled proportionally to 100 for the calculation.',
  'sim.tamamla': 'Make it 100',
  'serit.baslik': 'Seats',
  'serit.cogunluk': '301 = majority',
  'mod.projeksiyon': 'Projection',
  'mod.simulasyon': 'Your simulation',
  'dil.degistir': 'Türkçe',
  'paylas': 'Share',
  'paylas.kopyalandi': 'Link copied',
  'yukleniyor': 'Calculating…',
  'hata.genel': 'The simulation could not run: {mesaj}',
  'hata.tekrar': 'Try again',

  'ozet.tarih': '{tarih} · {tur} simulations · poll average',
  'ozet.simTarih': 'Your scenario · {tur} simulations',
  'ozet.cogunluk': '{ittifak} wins a majority in {p}% of simulations',
  'ozet.cogunlukYok': 'No alliance reaches a majority',
  'ozet.kimseYok': 'Chance that no alliance wins a majority: {p}%',
  'ozet.belirleyen': "The key question: will {parti} clear the threshold?",

  'cogunluk.baslik': 'Majority chances',
  'cogunluk.301': "Majority",
  'cogunluk.360': 'Can call a referendum',
  'cogunluk.400': 'Can amend the constitution',
  'cogunluk.medyan': "typically {s} seats",
  'cogunluk.aralik': "9 in 10 simulations: {alt}–{ust}",

  'meclis.baslik': 'Parliament',
  'meclis.aciklama': "Each dot is a seat; hover or tap to see the MP's electoral district. Shown is the single simulation closest to the forecast; it always sums to 600.",
  'meclis.ipucuSayi': '{n} from this district · {toplam} in total',
  'meclis.cizgi': '{e} seats',

  'harita.baslik': 'Electoral districts',
  'harita.aciklama': 'Colour shows the party most likely to come first in each district. Paler colour means the lead is uncertain.',
  'harita.ara': 'Search districts',
  'harita.araPlaceholder': 'Search a province or district',
  'harita.araTemizle': 'Clear search',
  'harita.araBos': 'No matching district',
  'harita.ipucu': 'Tap a district for details. Zoom with two fingers, Ctrl/⌘ + scroll, or the buttons.',
  'harita.yakinlas': 'Zoom in',
  'harita.uzaklas': 'Zoom out',
  'harita.sifirla': 'Whole country',
  'harita.ipucuTeker': "Hold {tus} while scrolling to zoom",
  'harita.osm': '© OpenStreetMap contributors',
  'harita.lejant.kesin': 'clear lead',
  'harita.lejant.belirsiz': 'uncertain',

  'bolge.sandalye': '{s} seats',
  'bolge.birincilik': 'Chance of coming first',
  'bolge.beklenen': 'Expected seats',
  'bolge.oy': 'Estimated vote',
  'bolge.kapat': 'Close',
  'bolge.beklenenDagilim': 'expected split',
  'bolge.birinciKisa': 'first {p}',
  'tema.koyu': 'Switch to dark theme',
  'tema.acik': 'Switch to light theme',
  'bolge.2023': '2023 result',

  'partiler.baslik': 'Parties',
  'partiler.parti': 'Party',
  'partiler.oy': 'Vote',
  'partiler.sandalye': 'Seats',
  'partiler.aralik': "Likely range",
  'partiler.baraj': "Clears threshold",
  'partiler.barajAlti': 'below threshold',
  'partiler.ittifakla': 'with {ittifak}',
  'partiler.ittifaksiz': 'no alliance',
  'partiler.fark': 'vs projection',

  'dagilim.baslik': '{ittifak} seat distribution',
  'dagilim.aciklama': 'Seats won by {ittifak} across {tur} simulations. Right of the line is a majority.',

  'kosul.baslik': 'Threshold uncertainty',
  'kosul.aciklama': 'How parties near the threshold change the outcome:',
  'kosul.gecme': '{parti} clears the threshold in {p}% of simulations.',
  'kosul.gecerse': 'If it clears',
  'kosul.gecmezse': 'If it falls short',
  'kosul.satir': '{ittifak} majority chance',
  'kosul.yok': 'No party is near the threshold right now.',

  'sim.baslik': 'Build your scenario',
  'sim.oylar': 'Vote shares and alliances',
  'sim.oylarAciklama': 'Domestic vote shares. If they do not add up to 100 they are scaled proportionally.',
  'sim.toplam': 'Total {t}%',
  'sim.ittifaklar': 'Alliances',
  'sim.ittifaklarAciklama': 'Alliances only count for the threshold; seats go by each party\'s own vote.',
  'sim.ittifaksiz': 'No alliance',
  'sim.yeniIttifak': 'New alliance',
  'sim.baraj': 'National threshold',
  'sim.barajDeger': '{b}%',
  'sim.sapma': 'Apply historical polling bias',
  'sim.sapmaAciklama': "When on, {kaybeden} loses 2 points, shared among {kazananlar}. Polls erred in this direction in the last four elections. Not used in the official projection.",
  'sim.sifirla': 'Reset to projection',
  'sim.anlik': 'Seats update instantly; probabilities follow within a few hundred milliseconds.',
  'sim.karsilastir': 'Compare with projection',
  'sim.projeksiyon': 'Projection',
  'sim.senin': 'Your scenario',

  'yontem.baslik': 'Method and assumptions',
  'yontem.metin': 'National vote shares come from the poll average: each poll is weighted by the pollster\'s 2023 accuracy and sample size, and systematic pollster bias is corrected. These shares are distributed to the 87 districts with a transition model built on 2023 district results, then converted to seats with D\'Hondt and the 7% threshold. Polling error and regional swings are simulated over 5,000 Monte Carlo runs. Assumptions about alliances and new parties are provisional and will be updated.',
  'yontem.ayrinti': 'Method details',

  'anket.baslik': 'Polling trend',
  'anket.aciklama': 'Weighted average of {anket} polls from {sirket} pollsters since {kirilma}. Select a party to see its polls and uncertainty band.',
  'anket.odakla': 'Party to highlight in the chart',
  'anket.baraj': '7% threshold',
  'anket.ozet': 'Poll average on {tarih}: {degerler}',
  'anket.not': 'Weights: pollster accuracy in 2023, sample size and number of polls from the same pollster. Band: ±1 standard deviation.',
  'son.baslik': 'Latest polls',
  'son.aciklama': 'Polls in the average, newest first. Pollster names link to the publication.',
  'son.sirket': 'Pollster',
  'son.orneklem': 'n = {n}',
  'son.tumu': 'Show all ({n})',
  'son.daha': 'Show fewer',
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

  tarih = (iso: string): string =>
    new Date(iso).toLocaleDateString(this.dil === 'tr' ? 'tr-TR' : 'en-GB', {
      day: 'numeric',
      month: 'long',
      year: 'numeric',
    })
}

export const ceviri = new Ceviri()
export const t = ceviri.t
