/**
 * public/data/*.json dosyalarının tipleri ve yükleyicileri.
 * Dosyalar pipeline/ betikleriyle üretilir (bkz. pipeline/README.md).
 */

/** 2023 taban partileri; bolgeler.json içindeki dizilerin sırası. */
export type TabanParti =
  | 'akp' | 'chp' | 'mhp' | 'iyi' | 'ysp' | 'yrp' | 'zafer' | 'tip' | 'bbp' | 'memleket' | 'diger'

export interface Bolge {
  /** ASCII kimlik: 'adana', 'istanbul1' … */
  id: string
  /** Görünen ad: 'Adana', 'İstanbul I' … */
  ad: string
  il: string
  ilAd: string
  /** NUTS-1 (İBBS-1) bölge kodu: 'TR1' … 'TRC' */
  nuts1: string
  sandalye: number
  /** 2023 YURT İÇİ geçerli oylar, `partiler` sırasıyla */
  oy: number[]
  /** Resmî 2023 sandalyeleri: akp, chp, mhp, iyi, ysp */
  mv2023: number[]
  /** Resmî 2023'te YRP + TİP'in aldığı toplam sandalye */
  digerMv2023: number
  /**
   * Yalnızca CHP adaylarının İYİ listesinden girdiği 7 bölgede: İYİ listesinin
   * oyunun CHP'ye ait sayılacak kısmı (2018 CHP / (CHP + İYİ) oranı).
   */
  ortakListeChpOrani?: number
}

export interface BolgeVerisi {
  aciklama: string
  partiler: TabanParti[]
  nuts1: Record<string, string>
  bolgeler: Bolge[]
  /**
   * Yurt dışı + gümrük oyları. YSK bunları her partinin yurt içi bölge
   * oylarıyla orantılı olarak seçim bölgelerine ekler.
   */
  yurtdisi: { oy: number[] }
  ulusal2023: { yurtici: number[]; sandalye: number[] }
}

const taban = import.meta.env.BASE_URL

export async function bolgeVerisiYukle(): Promise<BolgeVerisi> {
  const r = await fetch(`${taban}data/bolgeler.json`)
  if (!r.ok) throw new Error(`bolgeler.json yüklenemedi: ${r.status}`)
  return r.json()
}

export async function haritaYukle(): Promise<unknown> {
  const r = await fetch(`${taban}data/harita.topo.json`)
  if (!r.ok) throw new Error(`harita.topo.json yüklenemedi: ${r.status}`)
  return r.json()
}
