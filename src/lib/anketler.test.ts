import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { varsayimlar } from '../engine/varsayimlar'
import type { AnketVerisi } from './veri'

const ozet: { tarih: string; ortalama: Record<string, number>; sd: Record<string, number> } = JSON.parse(
  readFileSync(new URL('../../data/anketler/ozet.json', import.meta.url), 'utf8'),
)
const anket: AnketVerisi = JSON.parse(
  readFileSync(new URL('../../public/data/anketler.json', import.meta.url), 'utf8'),
)
const partiIdleri = new Set(varsayimlar.partiler.map((p) => p.id))

describe('data/anketler/ozet.json', () => {
  it('ortalama 100 eder ve her değer makul aralıktadır', () => {
    const toplam = Object.values(ozet.ortalama).reduce((a, b) => a + b, 0)
    expect(Math.abs(toplam - 100)).toBeLessThan(0.05)
    for (const v of Object.values(ozet.ortalama)) {
      expect(v).toBeGreaterThanOrEqual(0)
      expect(v).toBeLessThan(60)
    }
  })

  it('yalnızca varsayımlardaki partileri içerir', () => {
    for (const id of Object.keys(ozet.ortalama)) expect(partiIdleri.has(id)).toBe(true)
  })

  it('tarih geçerlidir', () => {
    expect(ozet.tarih).toMatch(/^\d{4}-\d{2}-\d{2}$/)
    expect(Number.isNaN(Date.parse(ozet.tarih))).toBe(false)
  })
})

describe('public/data/anketler.json', () => {
  it('özetle aynı günün ortalamasıdır', () => {
    expect(anket.tarih).toBe(ozet.tarih)
    for (const [id, v] of Object.entries(anket.partiler)) {
      expect(v.ort).toBe(ozet.ortalama[id])
    }
  })

  it('günlük seri kırılmadan ortalama tarihine kadar uzanır ve son değer ortalamayla eşleşir', () => {
    const gun = (Date.parse(anket.tarih) - Date.parse(anket.seri.baslangic)) / 86_400_000 + 1
    for (const [id, s] of Object.entries(anket.seri.partiler)) {
      expect(s.o).toHaveLength(gun)
      expect(s.s).toHaveLength(gun)
      expect(Math.abs(s.o[s.o.length - 1] - anket.partiler[id].ort)).toBeLessThanOrEqual(0.06)
    }
  })

  it('anketler yeniden eskiye sıralı, kırılmadan sonra ve şirketleri tanımlı', () => {
    expect(anket.anketler).toHaveLength(anket.anketSayisi)
    for (let k = 1; k < anket.anketler.length; k++) {
      expect(anket.anketler[k - 1].tarih >= anket.anketler[k].tarih).toBe(true)
    }
    for (const q of anket.anketler) {
      expect(q.tarih >= anket.kirilma).toBe(true)
      expect(anket.sirketler[q.sirket]).toBeDefined()
      for (const id of Object.keys(q.oylar)) expect(partiIdleri.has(id)).toBe(true)
    }
    expect(Object.keys(anket.sirketler)).toHaveLength(anket.sirketSayisi)
  })
})
