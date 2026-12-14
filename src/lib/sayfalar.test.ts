import { describe, expect, it } from 'vitest'
import { readFileSync } from 'node:fs'
import { bolgeUzunAd, bolgeYolu } from './sayfalar'

describe('düz sayfa adresleri', () => {
  const veri = JSON.parse(readFileSync(new URL('../../public/data/bolgeler.json', import.meta.url), 'utf8'))
  it('87 bölgenin adresi benzersiz ve yalnız küçük harf, rakam, tire', () => {
    const yollar = veri.bolgeler.map((b: { id: string }) => bolgeYolu(b.id))
    expect(new Set(yollar).size).toBe(87)
    for (const y of yollar) expect(y).toMatch(/^\/bolge\/[a-z0-9-]+$/)
  })
  it('çok bölgeli illerde "İstanbul 3. Bölge", tek bölgelide il adı', () => {
    expect(bolgeYolu('istanbul3')).toBe('/bolge/istanbul-3')
    expect(bolgeUzunAd({ id: 'istanbul3', ilAd: 'İstanbul', ad: 'İstanbul III' })).toBe('İstanbul 3. Bölge')
    expect(bolgeUzunAd({ id: 'adana', ilAd: 'Adana', ad: 'Adana' })).toBe('Adana')
  })
})
