import type { GecmisDosyasi } from './gecmis'
import type { OnHesapDosyasi } from './ozetle'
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
  /** Bir sonraki seçimin milletvekili sayısı (YSK 2026/109) */
  sandalye: number
  /** 2023 seçimindeki milletvekili sayısı */
  sandalye2023: number
  /** 2023 YURT İÇİ geçerli oylar, `partiler` sırasıyla (YSK 2023/1255) */
  oy: number[]
  /** 2023 kayıtlı seçmen (bölge tutanağı) */
  secmen2023: number
  /** 2023 oy kullanan */
  kullanan2023: number
  /** Bir sonraki seçim (`secim.tarih`) için kayıtlı seçmen tahmini */
  secmen: number
  /** Resmî 2023 sandalyeleri: akp, chp, mhp, iyi, ysp */
  mv2023: number[]
  /** Resmî 2023'te YRP + TİP'in aldığı toplam sandalye */
  digerMv2023: number
  /**
   * Yalnızca CHP adaylarının İYİ listesinden girdiği 7 bölgede: İYİ listesinin
   * oyunun CHP'ye ait sayılacak kısmı (2018 CHP / (CHP + İYİ) oranı).
   */
  ortakListeChpOrani?: number
  /**
   * Tersi, İYİ'nin liste vermediği 9 bölgede (YSK 2023/643): CHP listesinin oyunun İYİ'ye ait sayılacak kısmı
   * (2018 İYİ / (CHP + İYİ) oranı).
   */
  ortakListeIyiOrani?: number
  /** Bölge profili (`profil.yil` değerleri; paylar 0–1) */
  profil: BolgeProfili
  /** Profili en çok benzeyen üç bölgenin kimliği */
  benzer: string[]
  /**
   * Partinin 2023'te aday göstermediği bölgede bölge profili modelinin tahmin ettiği yurt içi oy payı
   * (pipeline/scripts/profil.py). Motor bunu varsayimlar.json `girmedigiBolgeler` kuralıyla kullanır.
   */
  gizliOy?: Partial<Record<TabanParti, number>>
  /**
   * 31 Mart 2024 yerel seçimi meclis oyu payları (büyükşehirde belediye meclisi, öteki illerde il genel meclisi;
   * YSK). Anahtarlar 2024 parti kimlikleri (dem, tip, zafer…); listesi olmayan parti yok.
   */
  yerel2024: Record<string, number>
  /**
   * Partinin 2024 meclis payının 2023 genel seçim payına oranı, partinin 2024'te listesi olan ilçelerden
   * (pipeline/scripts/yerel.py). Bu ilçeler bölgenin 2023 oyunun yarısından azını kapsıyorsa yok.
   */
  yerelOran?: Record<string, number>
}

export interface SinirDegisikligi {
  ilce: string
  kaynak: string
  hedef: string
  oy: number[]
  secmen2023: number
  kullanan2023: number
  belge: string
}

export interface BolgeProfili {
  /** 18+ nüfus içinde 18–24, 25–34, 35–44, 45–54, 55+ */
  yas: number[]
  /** 25+ nüfus içinde ilkokul ve altı, ortaokul, lise, yükseköğretim (bilinmeyen hariç) */
  egitim: number[]
  /** 65 yaş ve üstü / 18+ */
  p65: number
  /** Yüz yüze yükseköğretim öğrencisi / 18+ (kampüs ilçesine göre) */
  ogrenci: number
  /** Yaşlılık aylığı alan / 18+ (il değeri) */
  emekli: number
  /** Nüfusu başka ilde kayıtlı olanların payı (yüksek = göç almış) */
  gocmen: number
  /** İlçe SEGE-2022 endeksinin nüfus ağırlıklı ortalaması */
  sege: number
  /** SEGE sırası, 87 bölge içinde (1 = en gelişmiş) */
  segeSira: number
  /** Kişi / km² */
  yogunluk: number
}

export interface BolgeVerisi {
  aciklama: string
  /** Bir sonraki seçim: varsayılan tarih ve sandalye dağılımının kaynağı */
  secim: { tarih: string; sandalyeKaynagi: string }
  partiler: TabanParti[]
  nuts1: Record<string, string>
  bolgeler: Bolge[]
  /**
   * Yurt dışı + gümrük. 298 md. 94/B: her bölgenin geçerli oyu aynı oranda artırılır,
   * ek oy partilere yurt dışı paylarıyla bölünür.
   */
  yurtdisi: { oy: number[]; secmen2023: number; kullanan2023: number; secmen: number }
  ulusal2023: { yurtici: number[]; sandalye: number[] }
  /**
   * YSK 2026/109 ile bölge değiştiren ilçeler (Güdül: Ankara II → III). `bolgeler[]` oy ve 2023 seçmen alanları
   * 2023 sınırlarındadır; motor gelecek seçim hesabında ilçenin 2023 yurt içi oyunu (`partiler` sırasıyla),
   * seçmenini ve oy kullananını kaynaktan hedefe taşır. `secmen` (gelecek seçim tahmini) zaten 2026 sınırlarındadır.
   */
  sinirDegisiklikleri?: SinirDegisikligi[]
  /** Profil verisinin yılı, kaynağı ve Türkiye ortalaması (18+ nüfusla ağırlıklı) */
  profil: {
    yil: number
    kaynak: string
    ortalama: Pick<BolgeProfili, 'yas' | 'egitim' | 'p65' | 'ogrenci' | 'emekli' | 'gocmen'>
  }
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

/** public/data/gecmis.json: tahminin günlük kayıtları (bkz. lib/gecmis.ts). Yalnızca geçmiş bölümü görününce yüklenir. */
export async function gecmisYukle(): Promise<GecmisDosyasi> {
  const r = await fetch(`${taban}data/gecmis.json`)
  if (!r.ok) throw new Error(`gecmis.json yüklenemedi: ${r.status}`)
  return r.json()
}

/** public/data/anketler.json: anket ortalaması, günlük eğilim, son anketler, şirket ev etkileri. */
export interface AnketVerisi {
  /** Ortalamanın tarihi (YYYY-AA-GG) */
  tarih: string
  /** Yapısal kırılma: ortalama bu günden başlar */
  kirilma: string
  anketSayisi: number
  sirketSayisi: number
  /** Oy oranları yüzde puan cinsinden (29,9 = %29,9) */
  partiler: Record<string, { ort: number; sd?: number; otuzGunOnce?: number }>
  /** Günlük ortalama (o) ve standart sapma (s), `baslangic` gününden itibaren */
  seri: { baslangic: string; partiler: Record<string, { o: number[]; s: number[] }> }
  /** Yeniden eskiye */
  anketler: {
    sirket: string
    tarih: string
    bitis: string
    orneklem: number | null
    url: string | null
    oylar: Record<string, number>
  }[]
  sirketler: Record<
    string,
    { ad: string; anket: number; puan: number; puanli: boolean; ev: Record<string, number> }
  >
}

/** Önceden hesaplanmış projeksiyon (yalnız üretim derlemesinde var; bkz. ozetle.ts) */
export async function onHesapYukle(senaryoId: string): Promise<OnHesapDosyasi> {
  const r = await fetch(`${taban}data/projeksiyon-${senaryoId}.json`)
  if (!r.ok) throw new Error(`projeksiyon-${senaryoId}.json yüklenemedi (${r.status})`)
  return r.json()
}

export async function anketlerYukle(): Promise<AnketVerisi> {
  const r = await fetch(`${taban}data/anketler.json`)
  if (!r.ok) throw new Error(`anketler.json yüklenemedi: ${r.status}`)
  return r.json()
}
