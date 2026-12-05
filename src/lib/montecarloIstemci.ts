import type { MCSecenekleri, MCSonucu } from '../engine/montecarlo'
import type { Senaryo } from '../engine/tipler'
import type { MCIstek } from '../workers/montecarlo.worker'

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
      this.bekleyen = { id, reddet }
      worker.onmessage = (e: MessageEvent<Yanit>) => {
        const m = e.data
        if (m.id !== id) return
        if (m.tip === 'ilerleme') ilerleme?.(m.tamamlanan / tur)
        else {
          this.bekleyen = null
          if (m.tip === 'sonuc') coz(m.sonuc)
          else reddet(new Error(m.mesaj))
        }
      }
      worker.onerror = (e) => {
        this.bekleyen = null
        reddet(new Error(e.message))
      }
      // Svelte $state vekillerini düz nesneye çevir (structured clone için)
      const istek: MCIstek = { id, senaryo: JSON.parse(JSON.stringify(senaryo)), secenek }
      worker.postMessage(istek)
    })
  }

  kapat(): void {
    this.bekleyen?.reddet(new IptalEdildi())
    this.bekleyen = null
    this.worker?.terminate()
    this.worker = null
  }
}
