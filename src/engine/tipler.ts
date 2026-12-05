import type { TabanParti } from '../lib/veri'

/** Bir partinin 2023 tabanından coğrafi profilinin nasıl türetileceği. */
export type TabanKurali =
  /** 2023'te kendi listesiyle giren parti. */
  | { tur: 'mevcut'; kolon: TabanParti }
  /** Kaynak partinin 2023 coğrafyasını hedef oyları oranında paylaşan partiler (ör. YEP + CHP). */
  | { tur: 'bolunme'; kaynak: TabanParti }
  /** 2023'te olmayan parti: `duz` kadar her yere eşit, kalanı donör partilerin profili. */
  | { tur: 'yeni'; duz: number; donorler: Partial<Record<TabanParti, number>> }
  /** Hiçbir partiye atanmamış 2023 oyları. */
  | { tur: 'kalan' }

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

/** Yalnızca simülasyonda eklenebilen parti (anketlerde ayrı ölçülmez; projeksiyonda "Diğer" içinde). */
export interface EkParti extends PartiTanimi {
  /** Eklendiğinde verilen başlangıç oyu (yüzde); Diğer'den alınır */
  baslangic: number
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
}

export interface IttifakTanimi {
  id: string
  ad: string
  partiler: string[]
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
  ittifaklar: IttifakTanimi[]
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
