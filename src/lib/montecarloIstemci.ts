import type { MCSecenekleri, MCSonucu } from '../engine/montecarlo'
import type { Senaryo } from '../engine/tipler'
import type { MCHazirla, MCIstek } from '../workers/montecarlo.worker'
import { t } from './i18n.svelte'

/** Bir çalıştırmanın en uzun süresi; aşılırsa worker sonlandırılır */
const ZAMAN_ASIMI_MS = 90_000

type Yanit =
  | { id: number; tip: 'ilerleme'; tamamlanan: number }
  | { id: number; tip: 'sonuc'; sonuc: MCSonucu }
  | { id: number; tip: 'hata'; mesaj: string }

export class IptalEdildi extends Error {
  constructor() {
    super('Simülasyon iptal edildi')
  }
}

/**
 * Monte Carlo Web Worker istemcisi. Her yeni `calistir` çağrısı devam eden
 * simülasyonu iptal eder (worker sonlandırılıp yeniden başlatılır); böylece
 * kullanıcı sürgüyü oynatırken yalnızca son senaryonun sonucu gelir.
 */
export class MCIstemci {
  private worker: Worker | null = null
  private sonId = 0
  private bekleyen: { id: number; reddet: (e: Error) => void } | null = null

  private yeniWorker(): Worker {
    return new Worker(new URL('../workers/montecarlo.worker.ts', import.meta.url), { type: 'module' })
  }

  calistir(
    senaryo: Senaryo,
    secenek: Omit<MCSecenekleri, 'ilerleme'> = {},
    ilerleme?: (oran: number) => void,
  ): Promise<MCSonucu> {
    if (this.bekleyen) {
      this.bekleyen.reddet(new IptalEdildi())
      this.worker?.terminate()
      this.worker = null
    }
    const id = ++this.sonId
    const tur = secenek.tur ?? 5000
    const worker = (this.worker ??= this.yeniWorker())

    return new Promise<MCSonucu>((coz, reddet) => {
      // Worker yüklenemez, çöker ya da takılırsa: sonlandır ki bir sonraki çağrı temiz bir worker açsın
      const bitir = (hata: Error) => {
        clearTimeout(zamanlayici)
        if (this.bekleyen?.id === id) this.bekleyen = null
        worker.terminate()
        if (this.worker === worker) this.worker = null
        reddet(hata)
      }
      const zamanlayici = setTimeout(() => bitir(new Error(t('hata.zamanAsimi'))), ZAMAN_ASIMI_MS)
      this.bekleyen = {
        id,
        reddet: (e) => {
          clearTimeout(zamanlayici)
          reddet(e)
        },
      }
      worker.onmessage = (e: MessageEvent<Yanit>) => {
        const m = e.data
        if (m.id !== id) return
        if (m.tip === 'ilerleme') ilerleme?.(m.tamamlanan / tur)
        else {
          clearTimeout(zamanlayici)
          this.bekleyen = null
          if (m.tip === 'sonuc') coz(m.sonuc)
          else reddet(new Error(m.mesaj || t('hata.beklenmedik')))
        }
      }
      worker.onerror = (e) => {
        e.preventDefault?.()
        bitir(new Error(e.message || t('hata.hesapModulu')))
      }
      worker.onmessageerror = () => bitir(new Error(t('hata.beklenmedik')))
      // Svelte $state vekillerini düz nesneye çevir (structured clone için)
      const istek: MCIstek = { id, senaryo: JSON.parse(JSON.stringify(senaryo)), secenek }
      worker.postMessage(istek)
    })
  }

  /** Worker'ı önceden aç ve bölge verisini yükletip tabanı kurdur; ilk hesap beklemeden başlasın */
  isit(): void {
    if (this.worker) return
    this.worker = this.yeniWorker()
    this.worker.postMessage({ tip: 'hazirla' } satisfies MCHazirla)
  }

  kapat(): void {
    this.bekleyen?.reddet(new IptalEdildi())
    this.bekleyen = null
    this.worker?.terminate()
    this.worker = null
  }
}
