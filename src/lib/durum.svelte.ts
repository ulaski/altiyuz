/**
 * Uygulama durumu: veriler, projeksiyon ve kullanıcı senaryosu, Monte Carlo sonuçları,
 * URL ile paylaşım. Tek bir örnek (`durum`) tüm bileşenlerce paylaşılır.
 */
import type { MCSonucu } from '../engine/montecarlo'
import { varsayilanKatilim } from '../engine/katilim'
import { hesapla, type ProjeksiyonSonucu } from '../engine/projeksiyon'
import { tabanHazirla, type Taban23 } from '../engine/taban'
import type { IttifakTanimi, Senaryo } from '../engine/tipler'
import { dogrula, varsayimlar } from '../engine/varsayimlar'
import { olay } from './analitik'
import { merkezSandalye, uzlasiSandalye } from './gorunum'
import { ceviri, type Dil } from './i18n.svelte'
import { IptalEdildi, MCIstemci } from './montecarloIstemci'
import { onHesapAc, ozetle, type OnHesapDosyasi, type Ozet } from './ozetle'
import { ekPartiler, partiHaritasi, partiler } from './partiler'
import { ANKET_SD, ANKET_TARIHI, SENARYOLAR, VARSAYILAN_SENARYO, senaryoBul } from './varsayilanSenaryo'
import { projeksiyonGirdisi, senaryoOlustur, simPartileri, varsayilanSim, type SimDurumu } from './projeksiyonKur'
import { anketlerYukle, bolgeVerisiYukle, haritaYukle, onHesapYukle, type AnketVerisi, type BolgeVerisi } from './veri'

export type Mod = 'projeksiyon' | 'simulasyon'

export type { Ozet }

export const PROJEKSIYON_TARIHI = ANKET_TARIHI
const SIM_TUR = 3000

export { ekPartiler, partiler, partiHaritasi, SENARYOLAR, simPartileri, type SimDurumu }

/** İttifak adı: varsayımlardaki ittifaklar kendi adıyla, kullanıcınınkiler numarayla. */
export function ittifakAdi(i: IttifakTanimi): string {
  return i.ad
}

// ---------- URL ----------

/** Kullanıcının verdiği ittifak adı: kontrol karakterleri ve fazla boşluk atılır, en çok 40 karakter */
export function ittifakAdiTemizle(ad: string): string {
  return ad
    .replace(/[\u0000-\u001f\u007f]/g, '')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, 40)
    .trim()
}

/** İttifakın kendiliğinden aldığı ad mı: senaryodaki adı ya da "Yeni ittifak 2" (linke yazılmaz) */
function varsayilanAdMi(i: IttifakTanimi): boolean {
  if (Object.hasOwn(BILINEN_ITTIFAKLAR, i.id)) return i.ad === BILINEN_ITTIFAKLAR[i.id]
  return /^(Yeni ittifak|New alliance) \d+$/.test(i.ad)
}

/**
 * Senaryonun link parametreleri. `adlarla` false: yalnız hesabı etkileyen girdiler (ittifak adı sonucu değiştirmez;
 * ad değişince simülasyon yeniden hesaplanmaz, dokunulmamış senaryo projeksiyonun sonucunu kullanmaya devam eder).
 */
export function simKodla(s: SimDurumu, adlarla = true): URLSearchParams {
  const p = new URLSearchParams()
  p.set('o', simPartileri(s).map((x) => `${x.id}_${+(s.hedef[x.id] ?? 0).toFixed(1)}`).join('-'))
  p.set('i', s.ittifaklar.filter((i) => i.partiler.length).map((i) => `${i.id}_${i.partiler.join('.')}`).join('-'))
  p.set('b', String(s.baraj))
  if (s.sapma) p.set('s', '1')
  if (s.katilim !== null) p.set('k', String(s.katilim))
  if (adlarla) for (const i of s.ittifaklar) if (i.partiler.length && !varsayilanAdMi(i)) p.append('a', `${i.id}_${i.ad}`)
  return p
}

/**
 * İttifak adları (URL'deki ittifak kimliğinden ad bulmak için): senaryodakiler ve v3'ten önceki senaryolarda
 * kullanılıp kaldırılanlar. Eskiden paylaşılmış linkler ittifakları doğru adla açsın.
 */
const BILINEN_ITTIFAKLAR: Record<string, string> = {
  emek: 'Emek ve Özgürlük İttifakı',
  millet: 'Millet İttifakı',
  zads: 'Zafer–Anahtar–DEVA–Saadet İttifakı',
  ...Object.fromEntries(SENARYOLAR.flatMap((sn) => sn.ittifaklar.map((i) => [i.id, i.ad]))),
}

export function simCoz(p: URLSearchParams, senaryoId: string): SimDurumu | null {
  if (!p.has('o')) return null
  const s = varsayilanSim(senaryoId)
  const tabanEkli = s.ekli
  s.ekli = []
  for (const parca of p.get('o')!.split('-').slice(0, 40)) {
    const [id, v] = parca.split('_')
    if (!Object.hasOwn(partiHaritasi, id) || v === undefined || v === '' || !Number.isFinite(+v)) continue
    s.hedef[id] = Math.max(0, Math.min(100, +v))
    if (ekPartiler.some((e) => e.id === id) && !s.ekli.includes(id)) s.ekli.push(id)
  }
  // Linkte oyu olmayan ek parti senaryodan da ittifakından da çıkar
  for (const id of tabanEkli) {
    if (s.ekli.includes(id)) continue
    delete s.hedef[id]
    s.ittifaklar = s.ittifaklar.map((i) => ({ ...i, partiler: i.partiler.filter((x) => x !== id) }))
  }
  if (p.has('i') && /^[a-z0-9]+_[a-z.]+(-[a-z0-9]+_[a-z.]+)*$/.test(p.get('i')!)) {
    const bilinen = BILINEN_ITTIFAKLAR
    const kalan = partiler.find((x) => x.taban.tur === 'kalan')?.id
    const ittifakli = new Set<string>()
    const kimlikler = new Set<string>()
    let n = 0
    // Bozuk ya da elle değiştirilmiş link: yinelenen ittifak kimliği atlanır, bir parti yalnız ilk
    // ittifakında kalır, Diğer ittifaka giremez, en fazla 12 ittifak
    s.ittifaklar = p
      .get('i')!
      .split('-')
      .filter(Boolean)
      .slice(0, 12)
      .flatMap((parca) => {
        const [id, liste] = parca.split('_')
        if (kimlikler.has(id)) return []
        kimlikler.add(id)
        const ad = Object.hasOwn(bilinen, id) ? bilinen[id] : `${ceviri.t('sim.yeniIttifak')} ${++n}`
        const uyeler = (liste ?? '')
          .split('.')
          .filter((x) => x !== kalan && !ittifakli.has(x) && (partiler.some((p) => p.id === x) || s.ekli.includes(x)))
        for (const x of uyeler) ittifakli.add(x)
        return [{ id, ad, partiler: uyeler }]
      })
    // Senaryonun URL'de olmayan ittifaklarını boş olarak geri ekle ki seçicide görünsünler
    for (const i of senaryoBul(senaryoId).ittifaklar)
      if (!s.ittifaklar.some((x) => x.id === i.id)) s.ittifaklar.push({ ...i, partiler: [] })
  }
  const b = Number(p.get('b'))
  if (p.has('b') && p.get('b') !== '' && Number.isFinite(b) && b >= 0 && b <= 15) s.baraj = b
  s.sapma = p.get('s') === '1'
  const k = Number(p.get('k'))
  if (p.has('k') && Number.isFinite(k) && k >= 50 && k <= 99) s.katilim = k
  // Kullanıcının verdiği ittifak adları: "kimlik_ad"; bilinmeyen kimlik ve boş ad atlanır
  for (const parca of p.getAll('a').slice(0, 12)) {
    const j = parca.indexOf('_')
    const itt = j > 0 ? s.ittifaklar.find((i) => i.id === parca.slice(0, j)) : undefined
    const ad = itt ? ittifakAdiTemizle(parca.slice(j + 1)) : ''
    if (itt && ad) itt.ad = ad
  }
  // Oy girilmemiş ya da tanımları tutarsız senaryo açılmaz; çağıran varsayılana döner
  const toplam = simPartileri(s).reduce((a, x) => a + (s.hedef[x.id] ?? 0), 0)
  if (!(toplam > 0) || dogrula(simPartileri(s), s.ittifaklar.filter((i) => i.partiler.length)).length) return null
  return s
}

/**
 * Özetteki ittifak adlarını kullanıcının verdiği adlarla değiştirir. Ad hesabı etkilemediği için özet (ör.
 * dokunulmamış senaryoda projeksiyonun özeti) yeniden hesaplanmaz, yalnız adlar güncellenir.
 */
function adlariUygula(o: Ozet | null, ittifaklar: IttifakTanimi[]): Ozet | null {
  if (!o) return o
  const ad = new Map(ittifaklar.map((i) => [i.id, i.ad]))
  if (!o.bloklar.some((b) => ad.has(b.id) && ad.get(b.id) !== b.ad)) return o
  return { ...o, bloklar: o.bloklar.map((b) => (ad.has(b.id) ? { ...b, ad: ad.get(b.id)! } : b)) }
}

/** Merkez hesap; tanımsız senaryoda (ör. bütün oylar 0) sayfayı düşürmek yerine null */
function guvenliHesapla(s: Senaryo, taban: Taban23): ProjeksiyonSonucu | null {
  try {
    return hesapla(s, taban)
  } catch {
    return null
  }
}

// ---------- Durum ----------

class Durum {
  veri = $state.raw<BolgeVerisi | null>(null)
  topo = $state.raw<unknown>(null)
  taban = $state.raw<Taban23 | null>(null)
  yuklemeHatasi = $state('')
  /** Açılan paylaşım linki geçersizdi, varsayılan senaryo gösteriliyor */
  linkGecersiz = $state(false)
  /** Anket eğilimi ve listeleri; ana akışı beklettirmez, gelmezse ilgili bölümler gizlenir */
  anketler = $state.raw<AnketVerisi | null>(null)

  mod = $state<Mod>('projeksiyon')
  secilenBolge = $state<number | null>(null)

  /** Projeksiyonun seçili ittifak senaryosu */
  senaryoId = $state(VARSAYILAN_SENARYO)
  /**
   * Projeksiyon: her senaryonun özeti. Üretimde derlemede önceden hesaplanmış dosyadan gelir (bkz. ozetle.ts);
   * dosya yoksa ya da girdisi tutmuyorsa tarayıcıda Monte Carlo ile hesaplanır.
   */
  projeksiyonOzetleri = $state.raw<Record<string, Ozet>>({})
  projeksiyonHata = $state('')
  /**
   * Projeksiyon tarayıcıda mı hesaplanıyor? Yalnız o zaman, MC bitene kadar merkez hesap gösterilir; önceden
   * hesaplanmış dosya beklenirken gösterilmez (sayı önce merkezi, sonra uzlaşıyı gösterip zıplamasın).
   */
  private projeksiyonTarayicida = $state(false)
  /** Kullanıcı senaryosu */
  sim = $state<SimDurumu>(varsayilanSim())
  simMC = $state.raw<MCSonucu | null>(null)
  /** Senaryo projeksiyonun aynısıysa simülasyon projeksiyonun özetini kullanır */
  private simHazir = $state.raw<Ozet | null>(null)
  /**
   * Paylaşılan simülasyon linkiyle açılışta ilk Monte Carlo bekleniyor. Bu sırada anlık merkez hesap gösterilmez:
   * linki açan, paylaşanın gördüğü sayıyı ilk anda görsün (önce merkezi görüp sonra zıplamasın).
   */
  private simIlkBekleme = $state(false)
  /** Son başlatılan ve son biten simülasyonun girdisi (simKodla); aynı girdi yeniden hesaplanmaz */
  private simAnahtar = ''
  private simBitenAnahtar = ''
  simHesaplaniyor = $state(false)
  simHata = $state('')

  private projIstemciler = new Map<string, MCIstemci>()
  private simIstemci = new MCIstemci()

  /** Seçili senaryonun tanımı (ad, açıklama, ittifaklar) */
  senaryo = $derived(senaryoBul(this.senaryoId))
  projeksiyonSenaryo = $derived<Senaryo>(senaryoOlustur(varsayilanSim(this.senaryoId)))

  /** Projeksiyonun Monte Carlo özeti */
  projeksiyon = $derived<Ozet | null>(this.projeksiyonOzetleri[this.senaryoId] ?? null)
  /** Simülasyonun Monte Carlo özeti (sim senaryosunun ittifaklarıyla) */
  simulasyon = $derived<Ozet | null>(
    this.simMC ? ozetle(this.simMC, $state.snapshot(this.sim.ittifaklar)) : this.simHazir,
  )

  /** Kullanıcı senaryosunun anlık (gürültüsüz) sonucu: sürgü oynarken meclis bununla güncellenir */
  simMerkez = $derived<ProjeksiyonSonucu | null>(
    this.taban ? guvenliHesapla(senaryoOlustur($state.snapshot(this.sim) as SimDurumu), this.taban) : null,
  )
  projeksiyonMerkez = $derived<ProjeksiyonSonucu | null>(
    this.taban ? guvenliHesapla(this.projeksiyonSenaryo, this.taban) : null,
  )
  /** Projeksiyon modunda merkez hesap (MC öncesi) gösterilebilir mi */
  private projMerkez = $derived(this.projeksiyonTarayicida ? this.projeksiyonMerkez : null)

  /** Kullanıcı senaryosu projeksiyonun aynısı mı (hiç dokunulmamış) */
  simDokunulmamis = $derived(
    !this.sim.sapma &&
      simKodla(this.sim as SimDurumu, false).toString() === simKodla(varsayilanSim(this.senaryoId), false).toString(),
  )
  /**
   * Simülasyonun şu anki girdiye ait özeti: dokunulmamışsa projeksiyonunki (beklemeden), değilse hesap bittiyse
   * Monte Carlo özeti; hesap sürüyorsa null.
   */
  private simGecerli = $derived<Ozet | null>(
    this.simDokunulmamis && this.projeksiyon
      ? this.projeksiyon
      : this.simulasyon && !this.simHesaplaniyor
        ? this.simulasyon
        : null,
  )
  /** Simülasyonda merkez hesap (sürgü oynarken anlık geri bildirim); paylaşılan linkin ilk hesabında gösterilmez */
  private simMerkezGoster = $derived(this.simIlkBekleme ? null : this.simMerkez)

  /** Ekranda gösterilen özet: moda göre */
  aktif = $derived(
    this.mod === 'projeksiyon' ? this.projeksiyon : adlariUygula(this.simGecerli ?? this.simulasyon, this.sim.ittifaklar),
  )
  aktifMerkez = $derived(this.mod === 'projeksiyon' ? this.projeksiyonMerkez : this.simMerkez)
  /** Projeksiyonun sandalyeleri: uzlaşı meclisi (tam 600), MC yoksa merkez senaryo */
  projeksiyonSandalye = $derived<Record<string, number> | null>(
    this.projeksiyon
      ? uzlasiSandalye(this.projeksiyon.mc)
      : this.projMerkez
        ? merkezSandalye(this.projMerkez)
        : null,
  )
  /** Simülasyon sandalyeleri: sürgü oynarken anlık merkez, MC gelince uzlaşı meclisi */
  simSandalye = $derived<Record<string, number> | null>(
    this.simGecerli
      ? uzlasiSandalye(this.simGecerli.mc)
      : this.simMerkezGoster
        ? merkezSandalye(this.simMerkezGoster)
        : null,
  )
  aktifSandalye = $derived(this.mod === 'projeksiyon' ? this.projeksiyonSandalye : this.simSandalye)
  /**
   * Meclis grafiğindeki sandalyelerin bölgelere dağılımı (I × K). aktifSandalye ile aynı kaynaktan:
   * MC varsa uzlaşı meclisinin bölge sandalyeleri, yoksa merkez senaryonun.
   */
  aktifBolgeSandalye = $derived.by<{ partiler: string[]; v: ArrayLike<number> } | null>(() => {
    const proj = this.mod === 'projeksiyon'
    const oz = proj ? this.projeksiyon : this.simGecerli
    if (oz) return { partiler: oz.mc.partiler, v: oz.mc.uzlasiBolgeSandalye }
    const m = proj ? this.projMerkez : this.simMerkezGoster
    return m ? { partiler: m.partiler, v: m.bolgeSandalye } : null
  })
  /**
   * Bölge oyları (yurt dışı payı eklenmiş, D'Hondt'a giren) ve barajı geçenler; bölge kartı, bölge ayrıntısı ve
   * D'Hondt tablosu bununla kurulur. MC varsa her bölgede bütün simülasyonların oy payı ortancası (bölgede 1'e
   * ölçeklenmiş) × merkez hesabın bölge oyu; barajı geçen = merkez hesapta geçen ya da uzlaşı meclisinde sandalyesi
   * olan. Uzlaşı meclisi tek bir tur olmadığı için bu oyların D'Hondt'u kıl payı bölgelerde gösterilen sandalyeden
   * bir sandalye farklı çıkabilir (`DhondtTablosu` bunu söyler). MC yoksa merkez hesabın kendisi.
   */
  aktifOylar = $derived.by<{ partiler: string[]; bolgeOy: Float64Array; gecti: Uint8Array } | null>(() => {
    const proj = this.mod === 'projeksiyon'
    const oz = proj ? this.projeksiyon : this.simGecerli
    // Bölge oylarının toplamı her zaman merkez hesaptan; MC yokken merkez oyların kendisi yalnız izin varsa
    const m = proj ? this.projeksiyonMerkez : this.simMerkez
    if (!m || (!oz && !(proj ? this.projMerkez : this.simMerkezGoster))) return null
    if (!oz) return { partiler: m.partiler, bolgeOy: m.bolgeOy, gecti: m.gecti }
    const mc = oz.mc
    const K = mc.partiler.length
    const Km = m.partiler.length
    const km = mc.partiler.map((id) => m.partiler.indexOf(id))
    const I = mc.bolgePayOrtanca.length / K
    const bolgeOy = new Float64Array(I * K)
    for (let i = 0; i < I; i++) {
      let toplam = 0
      for (let j = 0; j < Km; j++) toplam += m.bolgeOy[i * Km + j]
      let pay = 0
      for (let k = 0; k < K; k++) pay += mc.bolgePayOrtanca[i * K + k]
      for (let k = 0; k < K; k++) bolgeOy[i * K + k] = pay > 0 ? (mc.bolgePayOrtanca[i * K + k] / pay) * toplam : 0
    }
    const gecti = Uint8Array.from(mc.partiler, (_, k) => (mc.uzlasiSandalye[k] > 0 || (km[k] >= 0 && m.gecti[km[k]]) ? 1 : 0))
    return { partiler: mc.partiler, bolgeOy, gecti }
  })
  /** 2023 bölge katılımlarının bir sonraki seçimin seçmeniyle ulusal karşılığı (yüzde) */
  varsayilanKatilim = $derived(this.taban ? varsayilanKatilim(this.taban) * 100 : 88.8)
  /** Meclis grafiğinde üstüne gelinen sandalyenin bölgesi (haritada vurgulanır) */
  vurguBolge = $state<number | null>(null)
  /**
   * İlk ekran gösterilebilir mi: veri yüklendi ve projeksiyon modunda özet hazır (ya da tarayıcıda hesaplanıyor,
   * ya da hata). Önceden hesaplanmış dosya bölge verisiyle birlikte gelir; ekran parça parça dolup kaymasın.
   */
  ilkEkranHazir = $derived(
    !!this.veri &&
      (this.mod === 'simulasyon'
        ? !this.simIlkBekleme || !!this.simHata
        : !!this.projeksiyon || this.projeksiyonTarayicida || !!this.projeksiyonHata),
  )
  /** Gösterilen olasılıklar eski mi (ilk yükleme ya da simülasyon yeniden hesaplanıyor) */
  bayat = $derived(!this.aktif || (this.mod === 'simulasyon' && !this.simGecerli))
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
    const sn = p.get('senaryo')
    if (sn && SENARYOLAR.some((x) => x.id === sn)) this.senaryoId = sn
    const s = simCoz(p, this.senaryoId)
    this.sim = s ?? varsayilanSim(this.senaryoId)
    if (p.has('o') && !s) this.linkGecersiz = true
    if (p.get('mod') === 'sim' || s) this.mod = 'simulasyon'
    // Paylaşılan linkle gelişler (Umami sorgu dizesini kaydetmediği için ayrıca sayılır)
    const gelis = s ? 'simulasyon' : p.has('o') ? 'gecersiz' : p.get('ref') === 'paylas' || sn ? 'projeksiyon' : null
    if (gelis) olay('paylasim-acildi', { tur: gelis })

    anketlerYukle()
      .then((a) => (this.anketler = a))
      .catch(() => {})
    // Önceden hesaplanmış projeksiyon bölge verisini beklemez; ikisi aynı anda iner
    this.projeksiyonYukle()
    // Simülasyonla açılış (paylaşılan link): hesap hemen, bölge verisini beklemeden başlar (worker veriyi kendisi
    // yükler); ilk ekran sonuç gelince gösterilir
    if (this.mod === 'simulasyon') {
      this.simIlkBekleme = true
      this.simHesaplaniyor = true
      void this.simCalistir($state.snapshot(this.sim) as SimDurumu)
    }

    try {
      const [veri, topo] = await Promise.all([bolgeVerisiYukle(), haritaYukle()])
      this.veri = veri
      this.topo = topo
      this.taban = tabanHazirla(veri)
    } catch (e) {
      this.yuklemeHatasi = e instanceof Error ? e.message : String(e)
      return
    }

    $effect.root(() => {
      let zamanlayici: ReturnType<typeof setTimeout> | undefined
      $effect(() => {
        const anlik = $state.snapshot(this.sim) as SimDurumu
        if (this.mod !== 'simulasyon') return
        // Sürgü oynatılmadan önce worker hazırlansın (bölge verisini yükleyip tabanı kursun)
        this.simIstemci.isit()
        clearTimeout(zamanlayici)
        const anahtar = simKodla(anlik, false).toString()
        // Bu girdi zaten hesaplanıyor ya da hesaplandı (ör. açılışta başlatılan ilk hesap)
        if (anahtar === this.simAnahtar) {
          if (anahtar === this.simBitenAnahtar) this.simHesaplaniyor = false
          return
        }
        this.simHesaplaniyor = true
        zamanlayici = setTimeout(() => this.simCalistir(anlik), 180)
      })
      let urlZamanlayici: ReturnType<typeof setTimeout> | undefined
      $effect(() => {
        // URL'yi durumla eşitle. Sürgü oynarken her olayda değil, durunca yazılır: Safari kısa sürede
        // çok sayıda replaceState çağrısını reddeder.
        const q = this.mod === 'simulasyon' ? simKodla($state.snapshot(this.sim) as SimDurumu) : new URLSearchParams()
        if (this.mod === 'simulasyon') q.set('mod', 'sim')
        if (this.senaryoId !== VARSAYILAN_SENARYO) q.set('senaryo', this.senaryoId)
        if (ceviri.dil !== 'tr') q.set('dil', ceviri.dil)
        const yeni = q.toString()
        clearTimeout(urlZamanlayici)
        urlZamanlayici = setTimeout(() => {
          try {
            history.replaceState(null, '', yeni ? `?${yeni}` : location.pathname)
          } catch {
            /* tarayıcı reddetti; bir sonraki değişiklikte yeniden denenir */
          }
        }, 250)
      })
    })
  }

  /**
   * Bütün senaryoların projeksiyonu, seçili olan önce. Üretimde önceden hesaplanmış dosyalar; yoksa (geliştirme
   * sunucusu) ya da girdisi tutmuyorsa senaryo kendi worker'ında hesaplanır.
   */
  projeksiyonYukle() {
    this.projeksiyonHata = ''
    const sira = [this.senaryoId, ...SENARYOLAR.map((x) => x.id).filter((id) => id !== this.senaryoId)]
    for (const id of sira) {
      const girdi = JSON.stringify(projeksiyonGirdisi(id))
      const dosya: Promise<OnHesapDosyasi | null> = import.meta.env.PROD ? onHesapYukle(id).catch(() => null) : Promise.resolve(null)
      dosya.then((d) => {
        const oz = d ? onHesapAc(d, girdi) : null
        if (oz) this.projeksiyonOzetleri = { ...this.projeksiyonOzetleri, [id]: oz }
        else this.projeksiyonHesapla(id)
      })
    }
  }

  private projeksiyonHesapla(id: string) {
    this.projeksiyonTarayicida = true
    let istemci = this.projIstemciler.get(id)
    if (!istemci) this.projIstemciler.set(id, (istemci = new MCIstemci()))
    const g = projeksiyonGirdisi(id)
    istemci
      .calistir(g.senaryo, g.secenek)
      .then((mc) => (this.projeksiyonOzetleri = { ...this.projeksiyonOzetleri, [id]: ozetle(mc, g.senaryo.ittifaklar) }))
      .catch((e) => {
        if (!(e instanceof IptalEdildi)) this.projeksiyonHata = e instanceof Error ? e.message : String(e)
      })
  }

  /**
   * Projeksiyon senaryosunu değiştirir. Kullanıcı simülasyonu önceki senaryonun aynısıysa (hiç
   * dokunulmamışsa) yeni senaryodan yeniden başlar.
   */
  senaryoSec(id: string) {
    if (id === this.senaryoId || !SENARYOLAR.some((x) => x.id === id)) return
    const dokunulmamis = simKodla($state.snapshot(this.sim) as SimDurumu).toString() === simKodla(varsayilanSim(this.senaryoId)).toString()
    this.senaryoId = id
    if (dokunulmamis && !this.sim.sapma) this.sim = varsayilanSim(id)
  }

  private async simCalistir(s: SimDurumu) {
    const anahtar = simKodla(s, false).toString()
    this.simAnahtar = anahtar
    this.simHata = ''
    const bitti = () => {
      this.simHesaplaniyor = false
      this.simIlkBekleme = false
      this.simBitenAnahtar = anahtar
    }
    if (!(simPartileri(s).reduce((a, x) => a + (s.hedef[x.id] ?? 0), 0) > 0)) {
      this.simHata = ceviri.t('sim.oyYok')
      bitti()
      return
    }
    // Senaryo projeksiyonun aynısıysa projeksiyonun (daha çok turlu) sonucunu kullan
    const id = this.senaryoId
    if (!s.sapma && simKodla(s, false).toString() === simKodla(varsayilanSim(id), false).toString()) {
      const proj = this.projeksiyonOzetleri[id] ?? (await this.projeksiyonBekle(id))
      if (proj) {
        if (this.simAnahtar !== anahtar) return
        this.simMC = null
        this.simHazir = proj
        bitti()
        return
      }
    }
    try {
      const mc = await this.simIstemci.calistir(senaryoOlustur(s), { tur: SIM_TUR, tarihselSapma: s.sapma, anketSd: ANKET_SD })
      this.simHazir = null
      this.simMC = mc
      bitti()
    } catch (e) {
      if (e instanceof IptalEdildi) return
      this.simHata = e instanceof Error ? e.message : String(e)
      bitti()
    }
  }

  private async projeksiyonBekle(id: string): Promise<Ozet | null> {
    for (let i = 0; i < 100 && !this.projeksiyonOzetleri[id] && !this.projeksiyonHata; i++) await new Promise((r) => setTimeout(r, 100))
    return this.projeksiyonOzetleri[id] ?? null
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
    this.sim = varsayilanSim(this.senaryoId)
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

  /** İttifakın adını değiştirir; boş ad senaryodaki adına döner (kullanıcının kurduğu ittifakta eski ad kalır) */
  ittifakAdiDegistir(id: string, ad: string) {
    const itt = this.sim.ittifaklar.find((i) => i.id === id)
    if (!itt) return
    const temiz = ittifakAdiTemizle(ad)
    itt.ad = temiz || (Object.hasOwn(BILINEN_ITTIFAKLAR, id) ? BILINEN_ITTIFAKLAR[id] : itt.ad)
  }

  /** Bölge seçimi; kaynak (harita, arama, kıl payı listesi, benzer bölgeler) analitik için */
  bolgeSec(i: number | null, kaynak: 'harita' | 'arama' | 'kilpayi' | 'benzer') {
    this.secilenBolge = i
    if (i !== null) olay('bolge', { kaynak, bolge: this.veri?.bolgeler[i]?.ad ?? String(i) })
  }

  /** Projeksiyonun paylaşım linki: seçili senaryo ve dil. ref=paylas: açılışta paylaşımla geliş sayılır, adres
   *  çubuğunda kalmaz (URL durumla eşitlenir) */
  projeksiyonLinki(): string {
    const q = new URLSearchParams({ ref: 'paylas' })
    if (this.senaryoId !== VARSAYILAN_SENARYO) q.set('senaryo', this.senaryoId)
    if (ceviri.dil !== 'tr') q.set('dil', ceviri.dil)
    return `${location.origin}${location.pathname}?${q}`
  }

  paylasimLinki(): string {
    const q = simKodla($state.snapshot(this.sim) as SimDurumu)
    q.set('mod', 'sim')
    if (this.senaryoId !== VARSAYILAN_SENARYO) q.set('senaryo', this.senaryoId)
    if (ceviri.dil !== 'tr') q.set('dil', ceviri.dil)
    return `${location.origin}${location.pathname}?${q}`
  }
}

export const durum = new Durum()
