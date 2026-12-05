// Yalnızca testlerde kullanılır.
import { readFileSync } from 'node:fs'
import type { BolgeVerisi } from '../lib/veri'
import type { PartiTanimi } from './tipler'

export const veri: BolgeVerisi = JSON.parse(
  readFileSync(new URL('../../public/data/bolgeler.json', import.meta.url), 'utf8'),
)

/** 2023'teki partilerin her biri kendi kolonuyla ("diger" kalan). */
export const partiler2023: PartiTanimi[] = veri.partiler.map((id) => ({
  id,
  ad: id,
  kisa: id,
  renk: '#000',
  taban: id === 'diger' ? { tur: 'kalan' } : { tur: 'mevcut', kolon: id },
}))

export const ittifaklar2023 = [
  { id: 'cumhur', ad: 'Cumhur', partiler: ['akp', 'mhp', 'yrp', 'bbp'] },
  { id: 'millet', ad: 'Millet', partiler: ['chp', 'iyi'] },
  { id: 'emek', ad: 'Emek', partiler: ['ysp', 'tip'] },
  { id: 'ata', ad: 'Ata', partiler: ['zafer'] },
]

/** 5 Aralık 2026 anket ortalaması (docs/arastirma/anket-raporu.md); BBP "diğer"den ayrıldı. */
export const anket20261205: Record<string, number> = {
  akp: 29.9, yep: 23.5, dem: 9.2, mhp: 7.6, iyi: 7.6, chp: 6.4,
  zafer: 3.9, anahtar: 3.4, yrp: 2.9, tip: 1.6, bbp: 1.0, diger: 3.0,
}
