/**
 * Tohumlanabilir rastgele sayı üreteci (xoshiro128**) ve dağılımlar.
 * Aynı tohum aynı diziyi verir; senaryo karşılaştırmasında "ortak rastgele sayılar"
 * kullanılarak farkların gürültüden değil senaryodan gelmesi sağlanır.
 */
export class Rastgele {
  private s0: number
  private s1: number
  private s2: number
  private s3: number
  private yedekNormal: number | null = null

  constructor(tohum: number) {
    // splitmix32 ile durum doldurma
    let x = tohum >>> 0
    const sm = () => {
      x = (x + 0x9e3779b9) >>> 0
      let z = x
      z = Math.imul(z ^ (z >>> 16), 0x85ebca6b) >>> 0
      z = Math.imul(z ^ (z >>> 13), 0xc2b2ae35) >>> 0
      return (z ^ (z >>> 16)) >>> 0
    }
    this.s0 = sm()
    this.s1 = sm()
    this.s2 = sm()
    this.s3 = sm()
  }

  /** Üretecin durumu (bir turu sonradan aynen tekrarlamak için) */
  durumAl(): [number, number, number, number, number] {
    return [this.s0, this.s1, this.s2, this.s3, this.yedekNormal ?? NaN]
  }

  durumKur(d: ArrayLike<number>): void {
    this.s0 = d[0] >>> 0
    this.s1 = d[1] >>> 0
    this.s2 = d[2] >>> 0
    this.s3 = d[3] >>> 0
    this.yedekNormal = Number.isNaN(d[4]) ? null : d[4]
  }

  /** [0, 1) aralığında düzgün dağılım */
  duzgun(): number {
    const sonuc = Math.imul(rotl(Math.imul(this.s1, 5), 7), 9) >>> 0
    const t = (this.s1 << 9) >>> 0
    this.s2 ^= this.s0
    this.s3 ^= this.s1
    this.s1 ^= this.s2
    this.s0 ^= this.s3
    this.s2 ^= t
    this.s3 = rotl(this.s3, 11)
    return sonuc / 4294967296
  }

  /** Standart normal (Box–Muller, ikili üretim) */
  normal(): number {
    if (this.yedekNormal !== null) {
      const v = this.yedekNormal
      this.yedekNormal = null
      return v
    }
    let u = 0
    while (u === 0) u = this.duzgun()
    const v = this.duzgun()
    const r = Math.sqrt(-2 * Math.log(u))
    this.yedekNormal = r * Math.sin(2 * Math.PI * v)
    return r * Math.cos(2 * Math.PI * v)
  }

  /** Birim varyansa ölçekli Student-t (5 serbestlik derecesi): kalın kuyruklu şoklar için */
  t5(): number {
    let chi = 0
    for (let i = 0; i < 5; i++) {
      const n = this.normal()
      chi += n * n
    }
    return (this.normal() / Math.sqrt(chi / 5)) * Math.sqrt(3 / 5)
  }
}

function rotl(x: number, k: number): number {
  return ((x << k) | (x >>> (32 - k))) >>> 0
}

const EPS = 1e-6
export function logit(p: number): number {
  const q = Math.min(Math.max(p, EPS), 1 - EPS)
  return Math.log(q / (1 - q))
}
export function expit(x: number): number {
  return 1 / (1 + Math.exp(-x))
}
