/// <reference lib="webworker" />
/**
 * Monte Carlo simülasyonunu ana iş parçacığının dışında çalıştırır.
 * Mesaj: { tip: 'hazirla' } (ön hazırlık, yanıtsız) ya da { id, senaryo, secenek } → yanıtlar: { id, tip: 'ilerleme', tamamlanan } ve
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

/** Ön hazırlık: bölge verisini yükle ve tabanı kur, yanıt yok (ilk hesap beklemeden başlasın) */
export interface MCHazirla {
  tip: 'hazirla'
}

let taban: Promise<Taban23> | null = null

/** Yükleme başarısız olursa önbelleğe alınmasın; bir sonraki istek yeniden denesin */
function tabanYukle(): Promise<Taban23> {
  return (taban ??= bolgeVerisiYukle()
    .then((v) => tabanHazirla(v))
    .catch((e) => {
      taban = null
      throw e
    }))
}

self.onmessage = async (e: MessageEvent<MCIstek | MCHazirla>) => {
  if ('tip' in e.data) {
    tabanYukle().catch(() => {})
    return
  }
  const { id, senaryo, secenek } = e.data
  try {
    const t = await tabanYukle()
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
      sonuc.uzlasiSandalye.buffer,
      sonuc.uzlasiBolgeSandalye.buffer,
    ])
  } catch (err) {
    self.postMessage({ id, tip: 'hata', mesaj: (err instanceof Error ? err.message : String(err)) || 'Bilinmeyen hata' })
  }
}
