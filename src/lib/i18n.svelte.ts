/**
 * Basit TR/EN çeviri katmanı. Anahtarlar Türkçe sözlükten türetilir; İngilizce
 * sözlük aynı anahtarları taşımak zorundadır (tip denetimiyle zorlanır).
 * Metin içinde {ad} biçimindeki yer tutucular `t(anahtar, { ad: … })` ile doldurulur.
 */

const tr = {
  'urun.alt': 'TBMM sandalye projeksiyonu',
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
  'ozet.belirleyen': 'Sonucu en çok {parti} partisinin barajı geçip geçmemesi belirliyor.',

  'cogunluk.baslik': 'Çoğunluk olasılıkları',
  'cogunluk.301': 'Salt çoğunluk',
  'cogunluk.360': 'Referanduma götürme',
  'cogunluk.400': 'Anayasayı doğrudan değiştirme',
  'cogunluk.medyan': 'medyan {s} sandalye',
  'cogunluk.aralik': '%90 aralık {alt}–{ust}',

  'meclis.baslik': 'Meclis dağılımı',
  'meclis.aciklama': 'Her nokta bir sandalye. Simülasyonların ortalaması, toplam her zaman 600.',
  'meclis.cizgi': '{e} sandalye',

  'harita.baslik': 'Seçim bölgeleri',
  'harita.aciklama': 'Renk, bölgede birinci gelme ihtimali en yüksek partiyi gösterir. Soluk renk, birinciliğin belirsiz olduğu anlamına gelir.',
  'harita.sec': 'Bölge seç',
  'harita.secPlaceholder': 'Listeden bir seçim bölgesi seç',
  'harita.ipucu': 'Ayrıntı için bir bölgeye dokun. İki parmakla, Ctrl/⌘ + tekerlekle ya da düğmelerle yakınlaştırabilirsin.',
  'harita.yakinlas': 'Yakınlaştır',
  'harita.uzaklas': 'Uzaklaştır',
  'harita.sifirla': 'Tüm Türkiye',
  'harita.ipucuTeker': 'Yakınlaştırmak için Ctrl ya da ⌘ tuşuna basılı tutarak kaydır',
  'harita.osm': '© OpenStreetMap katkıda bulunanlar',
  'harita.lejant.kesin': 'kesin önde',
  'harita.lejant.belirsiz': 'belirsiz',

  'bolge.sandalye': '{s} milletvekili',
  'bolge.birincilik': 'Birincilik ihtimali',
  'bolge.beklenen': 'Beklenen sandalye',
  'bolge.oy': 'Tahmini oy',
  'bolge.kapat': 'Kapat',
  'bolge.2023': '2023 sonucu',

  'partiler.baslik': 'Partiler',
  'partiler.parti': 'Parti',
  'partiler.oy': 'Oy',
  'partiler.sandalye': 'Sandalye',
  'partiler.aralik': '%90 aralık',
  'partiler.baraj': 'Baraj',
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
  'sim.sapmaAciklama': 'Son dört seçimde anketler hükümet bloğunu ortalama 2 puan düşük, ana muhalefeti 2 puan yüksek ölçtü.',
  'sim.sifirla': 'Projeksiyona dön',
  'sim.anlik': 'Sandalyeler anında, olasılıklar birkaç yüz milisaniyede güncellenir.',
  'sim.karsilastir': 'Projeksiyonla karşılaştır',
  'sim.projeksiyon': 'Projeksiyon',
  'sim.senin': 'Senin senaryon',

  'yontem.baslik': 'Yöntem ve varsayımlar',
  'yontem.metin': 'Ulusal oy oranları 2023 seçim bölgesi sonuçlarından geçiş modeliyle 87 bölgeye indirilir, D\'Hondt ve %7 baraj kuralıyla sandalyeye çevrilir. Anket hatası ve bölgesel sapmalar 5.000 Monte Carlo turuyla simüle edilir. İttifaklar ve yeni partilere dair varsayımlar geçicidir ve gelişmelere göre güncellenir.',
  'yontem.ayrinti': 'Yöntemin ayrıntısı',


} as const

export type Anahtar = keyof typeof tr

const en: Record<Anahtar, string> = {
  'urun.alt': 'Turkish parliament seat projection',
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
  'ozet.belirleyen': 'Whether {parti} clears the threshold matters most.',

  'cogunluk.baslik': 'Majority chances',
  'cogunluk.301': 'Simple majority',
  'cogunluk.360': 'Can call a referendum',
  'cogunluk.400': 'Can amend the constitution',
  'cogunluk.medyan': 'median {s} seats',
  'cogunluk.aralik': '90% range {alt}–{ust}',

  'meclis.baslik': 'Parliament',
  'meclis.aciklama': 'Each dot is a seat. Average across simulations; always sums to 600.',
  'meclis.cizgi': '{e} seats',

  'harita.baslik': 'Electoral districts',
  'harita.aciklama': 'Colour shows the party most likely to come first in each district. Paler colour means the lead is uncertain.',
  'harita.sec': 'Pick a district',
  'harita.secPlaceholder': 'Choose an electoral district',
  'harita.ipucu': 'Tap a district for details. Zoom with two fingers, Ctrl/⌘ + scroll, or the buttons.',
  'harita.yakinlas': 'Zoom in',
  'harita.uzaklas': 'Zoom out',
  'harita.sifirla': 'Whole country',
  'harita.ipucuTeker': 'Hold Ctrl or ⌘ while scrolling to zoom',
  'harita.osm': '© OpenStreetMap contributors',
  'harita.lejant.kesin': 'clear lead',
  'harita.lejant.belirsiz': 'uncertain',

  'bolge.sandalye': '{s} seats',
  'bolge.birincilik': 'Chance of coming first',
  'bolge.beklenen': 'Expected seats',
  'bolge.oy': 'Estimated vote',
  'bolge.kapat': 'Close',
  'bolge.2023': '2023 result',

  'partiler.baslik': 'Parties',
  'partiler.parti': 'Party',
  'partiler.oy': 'Vote',
  'partiler.sandalye': 'Seats',
  'partiler.aralik': '90% range',
  'partiler.baraj': 'Threshold',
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
  'sim.sapmaAciklama': 'In the last four elections polls underestimated the government bloc by about 2 points and overestimated the main opposition by 2.',
  'sim.sifirla': 'Reset to projection',
  'sim.anlik': 'Seats update instantly; probabilities follow within a few hundred milliseconds.',
  'sim.karsilastir': 'Compare with projection',
  'sim.projeksiyon': 'Projection',
  'sim.senin': 'Your scenario',

  'yontem.baslik': 'Method and assumptions',
  'yontem.metin': 'National vote shares are distributed to the 87 districts with a transition model built on 2023 district results, then converted to seats with D\'Hondt and the 7% threshold. Polling error and regional swings are simulated over 5,000 Monte Carlo runs. Assumptions about alliances and new parties are provisional and will be updated.',
  'yontem.ayrinti': 'Method details',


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
  yuzdeEtiket = (oran: number, basamak = 0): string =>
    this.dil === 'tr' ? `%${this.yuzde(oran, basamak)}` : `${this.yuzde(oran, basamak)}%`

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
