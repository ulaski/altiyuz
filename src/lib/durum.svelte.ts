/**
 * Uygulama durumu: veriler, projeksiyon ve kullanıcı senaryosu, Monte Carlo sonuçları,
 * URL ile paylaşım. Tek bir örnek (`durum`) tüm bileşenlerce paylaşılır.
 */
import type { MCSonucu } from '../engine/montecarlo'
import {
  barajdakiPartiler,
  blokOzeti,
  kosulluOzet,
  partiOzetleri,
  type BlokOzeti,
  type KosulluOzet,
  type PartiOzeti,
} from '../engine/ozet'
import { varsayilanKatilim } from '../engine/katilim'
import { hesapla, type ProjeksiyonSonucu } from '../engine/projeksiyon'
import { tabanHazirla, type Taban23 } from '../engine/taban'
import type { IttifakTanimi, Senaryo } from '../engine/tipler'
import { varsayimlar } from '../engine/varsayimlar'
import { merkezSandalye, tipikSandalye } from './gorunum'
import { ceviri, type Dil } from './i18n.svelte'
import { IptalEdildi, MCIstemci } from './montecarloIstemci'
import { ekPartiler, partiHaritasi, partiler } from './partiler'
import { ANKET_ORTALAMASI, ANKET_SD, ANKET_TARIHI } from './varsayilanSenaryo'
import { anketlerYukle, bolgeVerisiYukle, haritaYukle, type AnketVerisi, type BolgeVerisi } from './veri'

export type Mod = 'projeksiyon' | 'simulasyon'

export interface SimDurumu {
  hedef: Record<string, number>
  /** "Parti ekle" ile etkinleştirilen ek partiler, eklenme sırasıyla */
  ekli: string[]
  ittifaklar: IttifakTanimi[]
  baraj: number
  sapma: boolean
  /** Yurt içi ulusal katılım, yüzde; null: her bölgenin 2023 katılımı */
  katilim: number | null
}

/** Bir senaryonun Monte Carlo'dan türetilmiş, bileşenlere hazır özeti. */
export interface Ozet {
  mc: MCSonucu
  partiler: PartiOzeti[]
  /** Çoğunluk için değerlendirilen bloklar (ittifaklar ve ittifaksız partiler), medyana göre sıralı */
  bloklar: (BlokOzeti & { id: string; ad: string })[]
  /** Hiçbir bloğun 301'e ulaşamama olasılığı */
  pKimse: number
  /** Barajın eşiğindeki partiler için koşullu sonuç (öndeki bloğa göre) */
  kosullar: KosulluOzet[]
}

export const PROJEKSIYON_TARIHI = ANKET_TARIHI
const PROJEKSIYON_TUR = 5000
const SIM_TUR = 3000

export { ekPartiler, partiler, partiHaritasi }

function varsayilanSim(): SimDurumu {
  return {
    hedef: { ...ANKET_ORTALAMASI },
    ekli: [],
    ittifaklar: varsayimlar.ittifaklar.map((i) => ({ ...i, partiler: [...i.partiler] })),
    baraj: varsayimlar.baraj,
    sapma: false,
    katilim: null,
  }
}

/** Senaryodaki partiler: projeksiyon partileri, eklenen ek partiler ve en sonda "Diğer" */
export function simPartileri(s: Pick<SimDurumu, 'ekli'>) {
  const kalan = partiler.filter((p) => p.taban.tur === 'kalan')
  const ek = s.ekli.map((id) => ekPartiler.find((p) => p.id === id)).filter((p) => p !== undefined)
  return [...partiler.filter((p) => p.taban.tur !== 'kalan'), ...ek, ...kalan]
}

function senaryoOlustur(s: SimDurumu): Senaryo {
  return {
    partiler: simPartileri(s),
    ittifaklar: s.ittifaklar.filter((i) => i.partiler.length > 0),
    baraj: s.baraj,
    hedef: s.hedef,
    ...(s.katilim === null ? {} : { katilim: s.katilim }),
  }
}

/** İttifak adı: varsayımlardaki ittifaklar kendi adıyla, kullanıcınınkiler numarayla. */
export function ittifakAdi(i: IttifakTanimi): string {
  return i.ad
}

function ozetle(mc: MCSonucu, ittifaklar: IttifakTanimi[]): Ozet {
  const po = partiOzetleri(mc)
  const dolu = ittifaklar.filter((i) => i.partiler.length > 0)
  const ittifakli = new Set(dolu.flatMap((i) => i.partiler))
  const bloklar = [
    ...dolu.map((i) => ({ id: i.id, ad: i.ad, ...blokOzeti(mc, i.partiler) })),
    ...po
      .filter((p) => !ittifakli.has(p.id) && p.sandalye.ust > 0)
      .map((p) => ({ id: p.id, ad: partiHaritasi[p.id]?.ad ?? p.id, ...blokOzeti(mc, [p.id]) })),
  ].sort((a, b) => b.sandalye.medyan - a.sandalye.medyan || b.olasilik[301] - a.olasilik[301])
  const pKimse = Math.max(0, 1 - bloklar.reduce((t, b) => t + b.olasilik[301], 0))
  const onde = [...bloklar].sort((a, b) => b.olasilik[301] - a.olasilik[301])[0]
  const kosullar = onde
    ? barajdakiPartiler(mc)
        .map((p) => kosulluOzet(mc, p, onde.partiler))
        .sort((a, b) => etki(b) - etki(a))
    : []
  return { mc, partiler: po, bloklar, pKimse, kosullar }
}

/** Koşullu sonucun öndeki bloğun çoğunluk olasılığını ne kadar oynattığı */
export function etki(k: KosulluOzet): number {
  if (!k.gecerse || !k.gecmezse) return 0
  return Math.abs(k.gecerse.olasilik[301] - k.gecmezse.olasilik[301])
}

// ---------- URL ----------

function simKodla(s: SimDurumu): URLSearchParams {
  const p = new URLSearchParams()
  p.set('o', simPartileri(s).map((x) => `${x.id}_${+(s.hedef[x.id] ?? 0).toFixed(1)}`).join('-'))
  p.set('i', s.ittifaklar.filter((i) => i.partiler.length).map((i) => `${i.id}_${i.partiler.join('.')}`).join('-'))
  p.set('b', String(s.baraj))
  if (s.sapma) p.set('s', '1')
  if (s.katilim !== null) p.set('k', String(s.katilim))
  return p
}

function simCoz(p: URLSearchParams): SimDurumu | null {
  if (!p.has('o')) return null
  const s = varsayilanSim()
  for (const parca of p.get('o')!.split('-')) {
    const [id, v] = parca.split('_')
    if (!(id in partiHaritasi) || !Number.isFinite(+v)) continue
    s.hedef[id] = Math.max(0, Math.min(100, +v))
    if (ekPartiler.some((e) => e.id === id) && !s.ekli.includes(id)) s.ekli.push(id)
  }
  if (p.has('i') && /^[a-z0-9]+_[a-z.]+(-[a-z0-9]+_[a-z.]+)*$/.test(p.get('i')!)) {
    const bilinen = Object.fromEntries(varsayimlar.ittifaklar.map((i) => [i.id, i.ad]))
    let n = 0
    s.ittifaklar = p
      .get('i')!
      .split('-')
      .filter(Boolean)
      .map((parca) => {
        const [id, liste] = parca.split('_')
        const ad = bilinen[id] ?? `${ceviri.t('sim.yeniIttifak')} ${++n}`
        return {
          id,
          ad,
          partiler: (liste ?? '').split('.').filter((x) => partiler.some((p) => p.id === x) || s.ekli.includes(x)),
        }
      })
    // Bilinen ama URL'de olmayan ittifakları boş olarak geri ekle ki seçicide görünsünler
    for (const i of varsayimlar.ittifaklar)
      if (!s.ittifaklar.some((x) => x.id === i.id)) s.ittifaklar.push({ ...i, partiler: [] })
  }
  const b = Number(p.get('b'))
  if (Number.isFinite(b) && b >= 0 && b <= 15) s.baraj = b
  s.sapma = p.get('s') === '1'
  const k = Number(p.get('k'))
  if (p.has('k') && Number.isFinite(k) && k >= 50 && k <= 99) s.katilim = k
  return s
}

// ---------- Durum ----------

class Durum {
  veri = $state.raw<BolgeVerisi | null>(null)
  topo = $state.raw<unknown>(null)
  taban = $state.raw<Taban23 | null>(null)
  yuklemeHatasi = $state('')
  /** Anket eğilimi ve listeleri; ana akışı beklettirmez, gelmezse ilgili bölümler gizlenir */
  anketler = $state.raw<AnketVerisi | null>(null)

  mod = $state<Mod>('projeksiyon')
  secilenBolge = $state<number | null>(null)

  /** Projeksiyon */
  projeksiyonMC = $state.raw<MCSonucu | null>(null)
  projeksiyonHata = $state('')
  /** Kullanıcı senaryosu */
  sim = $state<SimDurumu>(varsayilanSim())
  simMC = $state.raw<MCSonucu | null>(null)
  simHesaplaniyor = $state(false)
  simHata = $state('')

  private projIstemci = new MCIstemci()
  private simIstemci = new MCIstemci()

  projeksiyonSenaryo = senaryoOlustur(varsayilanSim())

  /** Projeksiyonun Monte Carlo özeti */
  projeksiyon = $derived<Ozet | null>(
    this.projeksiyonMC ? ozetle(this.projeksiyonMC, this.projeksiyonSenaryo.ittifaklar) : null,
  )
  /** Simülasyonun Monte Carlo özeti (sim senaryosunun ittifaklarıyla) */
  simulasyon = $derived<Ozet | null>(this.simMC ? ozetle(this.simMC, $state.snapshot(this.sim.ittifaklar)) : null)

  /** Kullanıcı senaryosunun anlık (gürültüsüz) sonucu: sürgü oynarken meclis bununla güncellenir */
  simMerkez = $derived<ProjeksiyonSonucu | null>(
    this.taban ? hesapla(senaryoOlustur($state.snapshot(this.sim) as SimDurumu), this.taban) : null,
  )
  projeksiyonMerkez = $derived<ProjeksiyonSonucu | null>(
    this.taban ? hesapla(this.projeksiyonSenaryo, this.taban) : null,
  )

  /** Ekranda gösterilen özet: moda göre */
  aktif = $derived(this.mod === 'projeksiyon' ? this.projeksiyon : this.simulasyon)
  aktifMerkez = $derived(this.mod === 'projeksiyon' ? this.projeksiyonMerkez : this.simMerkez)
  /** Projeksiyonun sandalyeleri: tahmine en yakın simülasyon (tam 600), MC yoksa merkez senaryo */
  projeksiyonSandalye = $derived<Record<string, number> | null>(
    this.projeksiyon
      ? tipikSandalye(this.projeksiyon.mc)
      : this.projeksiyonMerkez
        ? merkezSandalye(this.projeksiyonMerkez)
        : null,
  )
  /** Simülasyon sandalyeleri: sürgü oynarken anlık merkez, MC gelince tahmine en yakın simülasyon */
  simSandalye = $derived<Record<string, number> | null>(
    this.simulasyon && !this.simHesaplaniyor
      ? tipikSandalye(this.simulasyon.mc)
      : this.simMerkez
        ? merkezSandalye(this.simMerkez)
        : null,
  )
  aktifSandalye = $derived(this.mod === 'projeksiyon' ? this.projeksiyonSandalye : this.simSandalye)
  /**
   * Meclis grafiğindeki sandalyelerin bölgelere dağılımı (I × K). aktifSandalye ile aynı kaynaktan:
   * MC varsa tipik turun bölge sandalyeleri, yoksa merkez senaryonun.
   */
  aktifBolgeSandalye = $derived.by<{ partiler: string[]; v: ArrayLike<number> } | null>(() => {
    const proj = this.mod === 'projeksiyon'
    const oz = proj ? this.projeksiyon : this.simulasyon && !this.simHesaplaniyor ? this.simulasyon : null
    if (oz) return { partiler: oz.mc.partiler, v: oz.mc.tipikBolgeSandalye }
    const m = proj ? this.projeksiyonMerkez : this.simMerkez
    return m ? { partiler: m.partiler, v: m.bolgeSandalye } : null
  })
  /**
   * Meclis grafiğindeki simülasyonun oyları: bölge oyları (yurt dışı payı eklenmiş, D'Hondt'a giren), barajı
   * geçenler, ülke geneli oy ve katılım. aktifBolgeSandalye ile aynı kaynaktan, D'Hondt tablosu bununla kurulur.
   */
  aktifOylar = $derived.by<{
    partiler: string[]
    bolgeOy: Float64Array
    gecti: Uint8Array
    toplamOy: Float64Array
    katilim: number
  } | null>(() => {
    const proj = this.mod === 'projeksiyon'
    const oz = proj ? this.projeksiyon : this.simulasyon && !this.simHesaplaniyor ? this.simulasyon : null
    if (oz) {
      const m = oz.mc
      return { partiler: m.partiler, bolgeOy: m.tipikBolgeOy, gecti: m.tipikGecti, toplamOy: m.tipikToplamOy, katilim: m.tipikKatilim }
    }
    const m = proj ? this.projeksiyonMerkez : this.simMerkez
    return m ? { partiler: m.partiler, bolgeOy: m.bolgeOy, gecti: m.gecti, toplamOy: m.toplamOy, katilim: m.ulusalKatilim } : null
  })
  /** 2023 bölge katılımlarının bir sonraki seçimin seçmeniyle ulusal karşılığı (yüzde) */
  varsayilanKatilim = $derived(this.taban ? varsayilanKatilim(this.taban) * 100 : 88.8)
  /** Meclis grafiğinde üstüne gelinen sandalyenin bölgesi (haritada vurgulanır) */
  vurguBolge = $state<number | null>(null)
  /** Gösterilen olasılıklar eski mi (ilk yükleme ya da simülasyon yeniden hesaplanıyor) */
  bayat = $derived(!this.aktif || (this.mod === 'simulasyon' && this.simHesaplaniyor))
  /** Kullanıcı senaryosundaki oyların toplamı (yüzde) */
  /** Simülasyondaki partiler (eklenen ek partiler dahil) */
  simPartiler = $derived(simPartileri(this.sim))
  /** Henüz eklenmemiş ek partiler ("Parti ekle" listesi) */
  eklenebilir = $derived(ekPartiler.filter((p) => !this.sim.ekli.includes(p.id)))
  simToplam = $derived(this.simPartiler.reduce((a, p) => a + (this.sim.hedef[p.id] ?? 0), 0))
  /** Tarihsel sapma düğmesinin açıklaması için: puan kaybeden ve kazanan partiler */
  sapmaPartileri = $derived.by(() => {
    const hukumet = partiler.filter((p) => p.hukumet).map((p) => p.kisa)
    const muhalefet = partiler
      .filter((p) => !p.hukumet && p.taban.tur !== 'kalan')
      .sort((a, b) => (this.sim.hedef[b.id] ?? 0) - (this.sim.hedef[a.id] ?? 0))[0]
    return { kaybeden: muhalefet?.kisa ?? '', kazananlar: hukumet.join(', ') }
  })
  aktifIttifaklar = $derived(this.mod === 'projeksiyon' ? this.projeksiyonSenaryo.ittifaklar : this.sim.ittifaklar)

  async baslat() {
    const p = new URLSearchParams(location.search)
    const dil = p.get('dil')
    if (dil === 'en' || dil === 'tr') ceviri.dil = dil as Dil
    const s = simCoz(p)
    if (s) this.sim = s
    if (p.get('mod') === 'sim' || s) this.mod = 'simulasyon'

    anketlerYukle()
      .then((a) => (this.anketler = a))
      .catch(() => {})

    try {
      const [veri, topo] = await Promise.all([bolgeVerisiYukle(), haritaYukle()])
      this.veri = veri
      this.topo = topo
      this.taban = tabanHazirla(veri)
    } catch (e) {
      this.yuklemeHatasi = e instanceof Error ? e.message : String(e)
      return
    }
    this.projeksiyonCalistir()

    $effect.root(() => {
      let zamanlayici: ReturnType<typeof setTimeout> | undefined
      $effect(() => {
        const anlik = $state.snapshot(this.sim) as SimDurumu
        if (this.mod !== 'simulasyon') return
        clearTimeout(zamanlayici)
        this.simHesaplaniyor = true
        zamanlayici = setTimeout(() => this.simCalistir(anlik), 180)
      })
      $effect(() => {
        // URL'yi durumla eşitle
        const q = this.mod === 'simulasyon' ? simKodla($state.snapshot(this.sim) as SimDurumu) : new URLSearchParams()
        if (this.mod === 'simulasyon') q.set('mod', 'sim')
        if (ceviri.dil !== 'tr') q.set('dil', ceviri.dil)
        const yeni = q.toString()
        history.replaceState(null, '', yeni ? `?${yeni}` : location.pathname)
      })
    })
  }

  async projeksiyonCalistir() {
    this.projeksiyonHata = ''
    try {
      this.projeksiyonMC = await this.projIstemci.calistir(this.projeksiyonSenaryo, { tur: PROJEKSIYON_TUR, anketSd: ANKET_SD })
    } catch (e) {
      if (!(e instanceof IptalEdildi)) this.projeksiyonHata = e instanceof Error ? e.message : String(e)
    }
  }

  private async simCalistir(s: SimDurumu) {
    this.simHata = ''
    // Senaryo projeksiyonun aynısıysa projeksiyonun (daha çok turlu) sonucunu kullan
    if (!s.sapma && JSON.stringify(simKodla(s).toString()) === JSON.stringify(simKodla(varsayilanSim()).toString())) {
      const proj = this.projeksiyonMC ?? (await this.projeksiyonBekle())
      if (proj) {
        this.simMC = proj
        this.simHesaplaniyor = false
        return
      }
    }
    try {
      const mc = await this.simIstemci.calistir(senaryoOlustur(s), { tur: SIM_TUR, tarihselSapma: s.sapma, anketSd: ANKET_SD })
      this.simMC = mc
      this.simHesaplaniyor = false
    } catch (e) {
      if (e instanceof IptalEdildi) return
      this.simHata = e instanceof Error ? e.message : String(e)
      this.simHesaplaniyor = false
    }
  }

  private async projeksiyonBekle(): Promise<MCSonucu | null> {
    for (let i = 0; i < 100 && !this.projeksiyonMC && !this.projeksiyonHata; i++) await new Promise((r) => setTimeout(r, 100))
    return this.projeksiyonMC
  }

  /** Oyları oranları koruyarak toplam 100'e ölçekler */
  simNormalize() {
    const t = this.simToplam
    if (t <= 0) return
    // Onda bire yuvarla; yuvarlama artığını en büyük partiye ver ki toplam tam 100 olsun
    const yeni = this.simPartiler.map((p) => ({ id: p.id, v: Math.round(((this.sim.hedef[p.id] ?? 0) * 1000) / t) }))
    const artik = 1000 - yeni.reduce((a, x) => a + x.v, 0)
    yeni.reduce((m, x) => (x.v > m.v ? x : m)).v += artik
    for (const x of yeni) this.sim.hedef[x.id] = x.v / 10
  }

  simSifirla() {
    this.sim = varsayilanSim()
  }

  /** Ek partiyi simülasyona katar; başlangıç oyu Diğer'den alınır (yetmezse toplam 100'e ölçeklenir) */
  partiEkle(id: string) {
    const p = ekPartiler.find((e) => e.id === id)
    if (!p || this.sim.ekli.includes(id)) return
    const kalan = partiler.find((x) => x.taban.tur === 'kalan')?.id
    const diger = kalan ? (this.sim.hedef[kalan] ?? 0) : 0
    const alinan = Math.min(diger, p.baslangic)
    if (kalan) this.sim.hedef[kalan] = Math.round((diger - alinan) * 10) / 10
    this.sim.hedef[id] = p.baslangic
    this.sim.ekli.push(id)
    if (alinan < p.baslangic) this.simNormalize()
  }

  /** Ek partiyi çıkarır; oyu Diğer'e döner, ittifaktan düşer */
  partiCikar(id: string) {
    if (!this.sim.ekli.includes(id)) return
    const kalan = partiler.find((x) => x.taban.tur === 'kalan')?.id
    if (kalan) this.sim.hedef[kalan] = Math.round(((this.sim.hedef[kalan] ?? 0) + (this.sim.hedef[id] ?? 0)) * 10) / 10
    delete this.sim.hedef[id]
    this.sim.ekli = this.sim.ekli.filter((x) => x !== id)
    for (const i of this.sim.ittifaklar) i.partiler = i.partiler.filter((x) => x !== id)
  }

  /** Partiyi bir ittifaka taşır (null: ittifaksız). */
  ittifakAta(parti: string, ittifakId: string | null) {
    for (const i of this.sim.ittifaklar) i.partiler = i.partiler.filter((p) => p !== parti)
    if (ittifakId === '__yeni') {
      const n = this.sim.ittifaklar.filter((i) => i.id.startsWith('y')).length + 1
      this.sim.ittifaklar.push({ id: `y${n}`, ad: `${ceviri.t('sim.yeniIttifak')} ${n}`, partiler: [parti] })
      return
    }
    const hedef = this.sim.ittifaklar.find((i) => i.id === ittifakId)
    if (hedef) hedef.partiler.push(parti)
  }

  paylasimLinki(): string {
    const q = simKodla($state.snapshot(this.sim) as SimDurumu)
    q.set('mod', 'sim')
    if (ceviri.dil !== 'tr') q.set('dil', ceviri.dil)
    return `${location.origin}${location.pathname}?${q}`
  }
}

export const durum = new Durum()
