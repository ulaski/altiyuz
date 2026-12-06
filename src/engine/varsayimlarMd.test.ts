import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { HEDEF, KAYNAK, uret } from '../../pipeline/scripts/build_varsayimlar_md.mjs'
import type { Varsayimlar } from './tipler'

const v = JSON.parse(readFileSync(KAYNAK, 'utf8')) as Varsayimlar

describe('VARSAYIMLAR.md', () => {
  it('varsayimlar.json ile güncel (değiştiyse: npm run docs:varsayimlar)', () => {
    expect(readFileSync(HEDEF, 'utf8')).toBe(uret(v))
  })

  it('her varsayım ve senaryo belgede', () => {
    const md = uret(v)
    for (const x of v.varsayimlarimiz) {
      expect(md).toContain(`<a id="${x.id}"></a>`)
      expect(md).toContain(x.etki)
    }
    for (const sn of v.senaryolar) expect(md).toContain(sn.aciklama)
  })
})
