import type { TabanParti } from '../lib/veri'

/** Bir partinin 2023 tabanından coğrafi profilinin nasıl türetileceği. */
export type TabanKurali =
  /**
   * 2023'te kendi listesiyle giren parti. `yerel`: 2023 bölge payı 2024 yerel meclis oyunun gösterdiği
   * coğrafyaya doğru eğilir (bkz. YerelEgim).
   */
  | { tur: 'mevcut'; kolon: TabanParti; yerel?: YerelEgim }
  /**
   * Kaynak partinin 2023 coğrafyasını hedef oyları oranında paylaşan partiler (ör. YEP + CHP).
   * `egim` (η): partinin kaynaktaki payının kaynağın bölge gücüne göre eğimi; φ_i ∝ ((q_i + 0,02) / (B + 0,02))^η.
   * Negatif η, kaynağın zayıf olduğu yerlerde daha büyük pay demektir (ayrılan partiler genelde daha düz dağılır).
   */
  | {
      tur: 'bolunme'
      kaynak: TabanParti
      egim?: number
      /** Monte Carlo'da η ~ N(egim; egimSd); verilmezse MC_PARAMETRELERI.sigmaBolunmeEgimi */
      egimSd?: number
      demografi?: DemografiEgilimi
    }
  /**
   * 2023'te olmayan parti: `duz` kadar her yere eşit, kalanı donör partilerin 2023 profili ve `yerelDonorler`
   * ile 2024 yerel meclis profili (2024 parti kimliğiyle; bölge payı / ülke ortalaması).
   */
  | {
      tur: 'yeni'
      duz: number
      donorler: Partial<Record<TabanParti, number>>
      yerelDonorler?: Record<string, number>
      demografi?: DemografiEgilimi
      /**
       * Düz bileşen bu 2023 partisinin bölge payı oranında küçülür: duz × (1 − q). Ör. 'ysp': milliyetçi bir yeni
       * parti DEM'in %60 aldığı bölgede ülke ortalaması kadar düz oy almaz.
       */
      duzHaric?: TabanParti
    }
  /** Hiçbir partiye atanmamış 2023 oyları. */
  | { tur: 'kalan' }

/**
 * 2024 yerel meclis oyuyla taban eğimi (oran karışımı): q'_i = (1 − λ)·q_i + λ·ρ·q_i·r_i, sonra satır yeniden
 * normalleştirilir. r_i: bölgede partinin 2024 meclis payının 2023 genel seçim payına oranı, yalnız partinin
 * 2024'te listesi olan ilçelerden (bolgeler.json `yerelOran`); ρ ulusal düzeyi korur. Oranı olmayan bölge aynen
 * kalır. Geri test: docs/arastirma/yerel-geri-test-raporu.md.
 */
export interface YerelEgim {
  /** bolgeler.json `yerelOran` anahtarı */
  olcu: string
  /** λ (0–1) */
  agirlik: number
  /** Monte Carlo'da λ ~ U(0; enFazla); verilmezse 2 × agirlik (en çok 1) */
  enFazla?: number
}

/**
 * Bölge profiline göre çarpan: anket kırılımındaki yaş ve eğitim gruplarının oranı, bölgenin yaş ve eğitim
 * yapısıyla ağırlıklanıp ülke ortalamasına bölünür; `guc` üssüyle uygulanır (0 = etkisiz, 1 = tam güç).
 */
export interface DemografiEgilimi {
  /** varsayimlar.json `demografi` tablosundaki kırılımın anahtarı */
  kirilim: string
  guc: number
}

/**
 * Anket kırılımı: yaş (18–24, 25–34, 35–44, 45–54, 55+) ve eğitim (ilkokul ve altı, ortaokul, lise,
 * yükseköğretim) gruplarında partinin göreli gücü. Ölçek önemsizdir; yalnızca gruplar arası oran kullanılır.
 */
export interface DemografiKirilimi {
  olcu: string
  yas?: number[]
  egitim?: number[]
  kaynak: string
}

export interface PartiTanimi {
  id: string
  ad: string
  kisa: string
  renk: string
  taban: TabanKurali
  /** Kazancın partinin güçlü olduğu yerlere yönelme üssü (0 = saf geçiş modeli). */
  theta?: number
  /** Monte Carlo'daki ortak hükümet bloğu hatası için işaret. */
  hukumet?: boolean
}

/**
 * Anketlerde ayrı ölçülmeyen parti: bir senaryonun `ekli` listesinde ya da simülasyonda "Parti ekle" ile
 * etkinleşir; aksi halde "Diğer" içinde kalır.
 */
export interface EkParti extends PartiTanimi {
  /** Eklendiğinde verilen başlangıç oyu (yüzde); Diğer'den alınır */
  baslangic: number
  /** Başlangıç oyunun belirsizliği (SD, puan); Monte Carlo'da anket ortalamasının belirsizliği yerine */
  sd?: number
}

/**
 * 2023'te bir partinin aday göstermediği bölgelerdeki gizli oyunun tahmini (bkz. varsayimlar.json).
 * Oran, partinin aynı NUTS-1 bölgesinde girdiği yerlerde `benzer` partilerin oyuna oranıdır;
 * tahmin edilen oy `kaynak` partilerden oranlı alınır, en fazla kaynak oyunun `tavan` kadarı.
 */
export interface GirmedigiBolgeKurali {
  parti: TabanParti
  benzer: TabanParti[]
  kaynak: TabanParti[]
  tavan: number
  /**
   * Bölge profili modelinin (bolgeler.json `gizliOy`) ağırlığı, 0–1. Gizli oy = (1 − a) × NUTS-1 oranı tahmini
   * + a × profil tahmini. Profil tahmini olmayan bölgede yalnızca oran kullanılır.
   */
  profilAgirligi?: number
  /**
   * 2024 yerel seçimi meclis oyunun ağırlığı, 0–1. Yerel tahmin = ρ24 × partinin 2024 meclis payı × bölge oyu;
   * ρ24, partinin 2023'te aday gösterdiği ve 2024'te liste çıkardığı bölgelerde 2023 oyu / 2024 meclis oyu.
   * Gizli oy = (1 − y) × (oran ve profil tahmini) + y × yerel tahmin. 2024'te listesi olmayan bölgede yerel yok sayılır.
   */
  yerelAgirligi?: number
  /**
   * Kaynak partilerin `tavan`ı dolunca kalan gizli oyun alınacağı partiler (oranlı), en fazla `tasmaTavan` × oyları.
   * Ör. TİP'e yakın seçmenin bir kısmı 2023'te TİP'in girmediği bölgede CHP'ye oy verdi.
   */
  tasma?: TabanParti[]
  tasmaTavan?: number
  /**
   * Kaynak partilerin bölgede düşemeyeceği taban: bu partinin 2024 yerel meclis payı (bolgeler.json `yerel2024`
   * anahtarı) × bölge oyu, 2023 kaynak oyunu aşmamak üzere. Ör. TİP'in gizli oyu alındıktan sonra YSP, DEM'in
   * 2024 meclis payının altına inmez; sığmayan kısım `tasma` partilerinden alınır.
   */
  kaynakTabani?: string
}

export interface IttifakTanimi {
  id: string
  ad: string
  partiler: string[]
  /**
   * Adı üyelerinden kurulur ("İYİ–Zafer–Anahtar İttifakı"): simülasyonda üyeler değişince ad da değişir.
   * Gerçek adı olan ittifaklarda (Cumhur, Millet…) yok; onların adı üyelerden bağımsız kalır.
   */
  adPartilerden?: boolean
}

/** Projeksiyonun bir ittifak senaryosu */
export interface IttifakSenaryosu {
  id: string
  ad: string
  aciklama: string
  en?: { ad: string; aciklama: string }
  /** Projeksiyona katılan ek partiler (ekPartiler kimlikleri) */
  ekli: string[]
  ittifaklar: IttifakTanimi[]
}

/** Arayüzde ve VARSAYIMLAR.md'de yazılı varsayım: ne varsayıyoruz, neden, değişirse etkisi */
export interface YaziliVarsayim {
  id: string
  grup: 'ittifak' | 'cografya' | 'belirsizlik' | 'kural'
  baslik: string
  ne: string
  neden: string
  etki: string
  en: { baslik: string; ne: string; neden: string; etki: string }
}

export interface Olay {
  tarih: string
  tur: string
  partiler: string[]
  aciklama: string
}

export interface Varsayimlar {
  surum: string
  /** Ülke barajı, yüzde (ör. 7) */
  baraj: number
  partiler: PartiTanimi[]
  /** Simülasyonda "Parti ekle" listesindeki partiler */
  ekPartiler: EkParti[]
  /** 2023'te aday göstermediği bölgelerde partinin gizli oyunu tahmin eden kurallar */
  girmedigiBolgeler: GirmedigiBolgeKurali[]
  /** Demografik eğilimler için anket kırılımları */
  demografi: Record<string, DemografiKirilimi>
  /** İttifak senaryoları; ilki varsayılan */
  senaryolar: IttifakSenaryosu[]
  /** Yazılı varsayımlar (arayüzdeki 'Varsayımlarımız' bölümü) */
  varsayimlarimiz: YaziliVarsayim[]
  olaylar: Olay[]
}

/**
 * Hesap motoruna giren senaryo.
 * `hedef`: partilerin YURT İÇİ ulusal oy payları (yüzde ya da oran; normalize edilir).
 * Anketler yurt içi örneklemle yapıldığı için girdi yurt içidir.
 */
export interface Senaryo {
  partiler: PartiTanimi[]
  ittifaklar: IttifakTanimi[]
  baraj: number
  hedef: Record<string, number>
  /** Yurt içi ulusal katılım, yüzde. Boşsa her bölgenin 2023 katılımı. */
  katilim?: number
}
