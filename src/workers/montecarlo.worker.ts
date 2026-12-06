/// <reference lib="webworker" />
/**
 * Monte Carlo simülasyonunu ana iş parçacığının dışında çalıştırır.
 * Mesaj: { id, senaryo, secenek } → yanıtlar: { id, tip: 'ilerleme', tamamlanan } ve
 * { id, tip: 'sonuc', sonuc } ya da { id, tip: 'hata', mesaj }.
 */
import { simuleEt, type MCSecenekleri } from '../engine/montecarlo'
import { tabanHazirla, type Taban23 } from '../engine/taban'
import type { Senaryo } from '../engine/tipler'
import { bolgeVerisiYukle } from '../lib/veri'

export interface MCIstek {
  id: number
  senaryo: Senaryo
  secenek: Omit<MCSecenekleri, 'ilerleme'>
}

let taban: Promise<Taban23> | null = null

self.onmessage = async (e: MessageEvent<MCIstek>) => {
  const { id, senaryo, secenek } = e.data
  try {
    // Yükleme başarısız olursa önbelleğe alınmasın; bir sonraki istek yeniden denesin
    taban ??= bolgeVerisiYukle()
      .then((v) => tabanHazirla(v))
      .catch((e) => {
        taban = null
        throw e
      })
    const t = await taban
    const sonuc = simuleEt(senaryo, t, {
      ...secenek,
      ilerleme: (tamamlanan) => self.postMessage({ id, tip: 'ilerleme', tamamlanan }),
    })
    self.postMessage({ id, tip: 'sonuc', sonuc }, [
      sonuc.sandalye.buffer,
      sonuc.gecti.buffer,
      sonuc.toplamPay.buffer,
      sonuc.bolgeOrtSandalye.buffer,
      sonuc.bolgeBirincilik.buffer,
      sonuc.bolgePayOrtanca.buffer,
      sonuc.bolgePayAlt.buffer,
      sonuc.bolgePayUst.buffer,
      sonuc.tipikBolgeSandalye.buffer,
      sonuc.tipikBolgeOy.buffer,
      sonuc.tipikToplamOy.buffer,
      sonuc.tipikGecti.buffer,
    ])
  } catch (err) {
    self.postMessage({ id, tip: 'hata', mesaj: (err instanceof Error ? err.message : String(err)) || 'Bilinmeyen hata' })
  }
}
