// Motor prototipi: Zafer (ve diğer kazananlar) için akış varyantları. Repo dosyaları değişmez.
// Çalıştırma: cd <repo kökü> && node docs/arastirma/scripts-kazanc/prototip_motor.mjs [a|b]
import fs from 'node:fs'
import path from 'node:path'
const KOK = process.cwd()
const { runnerImport } = await import(path.join(KOK, 'node_modules/vite/dist/node/index.js'))
const y = async (g) => (await runnerImport(path.join(KOK, g), { configFile: false, root: KOK, logLevel: 'error' })).module
const [kur, taban, proj, kat, snd, mc, gec, akisM] = await Promise.all(['src/lib/projeksiyonKur.ts', 'src/engine/taban.ts',
  'src/engine/projeksiyon.ts', 'src/engine/katilim.ts', 'src/engine/sandalye.ts', 'src/engine/montecarlo.ts', 'src/lib/gecmis.ts',
  'src/engine/akis.ts'].map(y))
const SID = process.argv[2] ?? 'a'
const veri = JSON.parse(fs.readFileSync('public/data/bolgeler.json', 'utf8'))
const t = taban.tabanHazirla(veri)
const g = kur.projeksiyonGirdisi(SID)
const S = g.senaryo, P = S.partiler, K = P.length, I = t.I, R = I + 1
const T = proj.hedefDizisi(S)
const ag = kat.oyAgirliklari(t, proj.senaryoKaymasi(S, t))
const p0 = taban.yapisal(t, P, T)
const w = ag.w
let W = 0; for (let i = 0; i < I; i++) W += w[i]
const B = new Float64Array(K); for (let i = 0; i < I; i++) for (let k = 0; k < K; k++) B[k] += w[i] * p0[i * K + k] / W
const kz = [], kb = []; let Gamma = 0
for (let k = 0; k < K; k++) { const d = T[k] - B[k]; if (d > 1e-12) { kz.push(k); Gamma += d } else if (d < -1e-12) kb.push(k) }
const KIRPMA = 0.98
// Genel akış: aFn(k) → null (a=1) ya da R uzunluklu dizi
function akisGenel(aFn) {
  const a = new Map(); for (const k of kz) { const v = aFn(k); if (v) a.set(k, v) }
  const out = p0.slice()
  const D = new Float64Array(K * K)
  for (const j of kb) for (const k of kz) {
    if (a.has(k)) { let s = 0; const ak = a.get(k); for (let i = 0; i < I; i++) s += w[i] * p0[i * K + j] * ak[i] / W; D[j * K + k] = s } else D[j * K + k] = B[j]
  }
  let kirp = false
  for (let r = 0; r < R; r++) for (const j of kb) {
    const pj = p0[r * K + j]; if (pj <= 0) continue
    const f = new Map(); let c = 0
    for (const k of kz) { const d = D[j * K + k]; if (d <= 0) continue; const v = (B[j] - T[j]) * (T[k] - B[k]) / Gamma * pj * (a.has(k) ? a.get(k)[r] : 1) / d; f.set(k, v); c += v }
    let o = 1; if (c > KIRPMA * pj) { o = KIRPMA * pj / c; if (r < I) kirp = true }
    for (const [k, v] of f) { out[r * K + k] += v * o; out[r * K + j] -= v * o }
  }
  if (kirp) akisM.yenidenMerkezle(out, R, K, w, T, 5)
  return { p: out, kirp }
}
const aTheta = (k, th, kappa) => Float64Array.from({ length: R }, (_, r) => Math.pow((p0[r * K + k] + kappa) / (B[k] + kappa), th))
// tek geçişli karma: a = (1−m) + m·(p/B)/(L_r/Γ), L_r = Σ_j p_rj (B_j−T_j)/B_j
const Lr = Float64Array.from({ length: R }, (_, r) => { let s = 0; for (const j of kb) s += p0[r * K + j] * (B[j] - T[j]) / B[j]; return s / Gamma })
const aKarma = (k, m) => Float64Array.from({ length: R }, (_, r) => Lr[r] > 0 ? (1 - m) + m * (p0[r * K + k] / B[k]) / Lr[r] : 0)
const idx = Object.fromEntries(P.map((p, k) => [p.id, k]))
const kzId = kz.map(k => P[k].id)
const mevcutKz = kz.filter(k => S.partiler[k].taban?.tur === 'mevcut' && !(P[k].theta > 0)).map(k => P[k].id) // DEM/TİP kendi θ'sını korur
const th0 = (k) => (P[k].theta ?? 0) ? aTheta(k, P[k].theta, 0.02) : null
const tek = (id, fn) => (k) => k === idx[id] ? fn(k) : th0(k)
const cok = (ids, fn) => (k) => ids.includes(P[k].id) ? fn(k) : th0(k)
const V = [
  ['0 bugün (θ=0)', th0],
  ['Zafer θ=0,5 κ=0,02', tek('zafer', k => aTheta(k, 0.5, 0.02))],
  ['Zafer θ=1 κ=0,02', tek('zafer', k => aTheta(k, 1, 0.02))],
  ['Zafer θ=1 κ=0,01', tek('zafer', k => aTheta(k, 1, 0.01))],
  ['Zafer θ=1 κ=0', tek('zafer', k => aTheta(k, 1, 0))],
  ['Zafer karma m=0,5', tek('zafer', k => aKarma(k, 0.5))],
  ['Zafer karma m=0,75', tek('zafer', k => aKarma(k, 0.75))],
  ['Zafer oranlı m=1', tek('zafer', k => aKarma(k, 1))],
  ['mevcut kazananlar θ=0,5 κ=0,02 (' + mevcutKz.join(',') + ')', cok(mevcutKz, k => aTheta(k, 0.5, 0.02))],
  ['mevcut kazananlar θ=1 κ=0,02', cok(mevcutKz, k => aTheta(k, 1, 0.02))],
  ['mevcut kazananlar karma m=0,5', cok(mevcutKz, k => aKarma(k, 0.5))],
]
const ad = veri.bolgeler.map(b => b.ad)
const yogunAd = ['Ağrı', 'Batman', 'Bingöl', 'Bitlis', 'Diyarbakır', 'Hakkâri', 'Iğdır', 'Kars', 'Mardin', 'Muş', 'Şanlıurfa', 'Siirt', 'Şırnak', 'Tunceli', 'Van']
const yogun = yogunAd.map(n => ad.indexOf(n)); if (yogun.includes(-1)) throw new Error('il adı: ' + yogunAd.filter(n => !ad.includes(n)))
const goster = ['Muş', 'Bingöl', 'Adıyaman', 'Elazığ', 'Diyarbakır', 'Şanlıurfa', 'Van', 'Hakkâri', 'Ankara I', 'İzmir I', 'İstanbul III', 'Antalya', 'Osmaniye']
const kzf = idx.zafer
const y24 = veri.bolgeler.map(b => b.yerel2024?.zafer ?? 0)
function sandalye(p) {
  const bolgeOy = new Float64Array(I * K)
  const s = snd.sandalyeDagit({ p, K, w, A: ag.A, sandalye: t.sandalye, partiler: P, ittifaklar: S.ittifaklar, baraj: S.baraj / 100, bolgeOy })
  return s
}
console.log(`Senaryo ${SID}; kazananlar: ${kzId.join(', ')}; kaybedenler: ${kb.map(k => P[k].id).join(', ')}; Γ=${(Gamma * 100).toFixed(2)}`)
console.log('Zafer tabanı (yapısal sonrası) ulusal %' + (B[kzf] * 100).toFixed(2) + ' → hedef %' + (T[kzf] * 100).toFixed(2))
// motorla tutarlılık denetimi
{ const m = proj.hesapla(S, t); const q = akisGenel(th0).p; let e = 0; for (let i = 0; i < I * K; i++) e = Math.max(e, Math.abs(q[i] - m.bolgePay[i])); console.log('denetim: kopya akış − motor en büyük fark', e.toExponential(2)) }
let ref = null
const cikti = []
for (const [isim, aFn] of V) {
  const { p, kirp } = akisGenel(aFn)
  const s = sandalye(p)
  // ulusal denetim
  let nz = 0; for (let i = 0; i < I; i++) nz += w[i] * p[i * K + kzf] / W
  let wy = 0, zy = 0, by = 0; for (const i of yogun) { wy += w[i]; zy += w[i] * p[i * K + kzf]; by += w[i] * p0[i * K + kzf] }
  // 2024 yerel coğrafyasıyla biçim uyumu: Zafer'in 2024 listesi olan bölgelerde, düzey eşitlenmiş wMAE ve log-oran sapması
  let a1 = 0, a2 = 0, ws = 0; for (let i = 0; i < I; i++) if (y24[i] > 0) { a1 += w[i] * p[i * K + kzf]; a2 += w[i] * y24[i]; ws += w[i] }
  const olcek = a2 / a1; let mae = 0, lg = 0
  for (let i = 0; i < I; i++) if (y24[i] > 0) { mae += w[i] * Math.abs(p[i * K + kzf] * olcek - y24[i]) / ws; lg += w[i] * Math.abs(Math.log(p[i * K + kzf] * olcek / y24[i])) / ws }
  const itt = Object.fromEntries(S.ittifaklar.map(it => [it.id, it.partiler.reduce((a, id) => a + (idx[id] !== undefined ? s.sandalye[idx[id]] : 0), 0)]))
  if (!ref) ref = { p, s }
  let degisen = 0; for (let i = 0; i < I * K; i++) degisen += Math.abs(s.bolgeSandalye[i] - ref.s.bolgeSandalye[i]); degisen /= 2
  let enB = 0, enK = -1, enI = -1; for (let i = 0; i < I; i++) for (let k = 0; k < K; k++) if (k !== kzf) { const d = Math.abs(p[i * K + k] - ref.p[i * K + k]); if (d > enB) { enB = d; enK = k; enI = i } }
  const sat = {
    isim, kirp, zaferUlusal: nz * 100, yogunZafer: zy / wy * 100, yogunTaban: by / wy * 100,
    iller: Object.fromEntries(goster.map(n => [n, +(p[ad.indexOf(n) * K + kzf] * 100).toFixed(2)])),
    sandalye: Object.fromEntries(P.map((pt, k) => [pt.id, s.sandalye[k]]).filter(([, v]) => v > 0)), ittifak: itt, degisen,
    y24mae: mae * 100, y24log: lg, enBuyukDigerFark: enI >= 0 ? `${P[enK].id}@${ad[enI]} ${(enB * 100).toFixed(2)}` : '',
    zaferSandalyeBolge: ad.filter((_, i) => s.bolgeSandalye[i * K + kzf] > 0).map((n, _, arr) => n).length,
  }
  cikti.push(sat)
  console.log(`\n## ${isim}${kirp ? ' [kırpma]' : ''}`)
  console.log(`  Zafer ulusal ${sat.zaferUlusal.toFixed(2)} | 15 HDP/DEM-yoğun il: taban ${sat.yogunTaban.toFixed(2)} → ${sat.yogunZafer.toFixed(2)} (${(sat.yogunZafer / sat.yogunTaban).toFixed(2)}×)`)
  console.log('  ' + goster.map(n => `${n} ${sat.iller[n].toFixed(2)} (${(sat.iller[n] / (p0[ad.indexOf(n) * K + kzf] * 100)).toFixed(1)}×)`).join(' | '))
  console.log('  sandalye: ' + Object.entries(sat.sandalye).map(([a, b]) => `${a} ${b}`).join(' ') + ' | ittifak: ' + Object.entries(itt).map(([a, b]) => `${a} ${b}`).join(' ') + ` | bugüne göre el değiştiren sandalye: ${degisen}`)
  console.log(`  2024 yerel Zafer coğrafyasıyla biçim farkı (düzey eşitlenmiş): wMAE ${sat.y24mae.toFixed(3)} puan, ort. |log oran| ${lg.toFixed(3)} | diğer partilerde en büyük bölge farkı: ${sat.enBuyukDigerFark}`)
}
console.log('\ntaban (yapısal sonrası) Zafer %: ' + goster.map(n => `${n} ${(p0[ad.indexOf(n) * K + kzf] * 100).toFixed(2)}`).join(' | '))
console.log('2024 yerel meclis Zafer %: ' + goster.map(n => `${n} ${(y24[ad.indexOf(n)] * 100).toFixed(2)}`).join(' | '))
// Monte Carlo (yalnız motorun desteklediği θ varyantları)
if (process.argv[3] === 'mc') {
  for (const th of [0, 0.5, 1]) {
    const S2 = { ...S, partiler: P.map(p => p.id === 'zafer' ? { ...p, theta: th } : p) }
    const r = mc.simuleEt(S2, t, g.secenek); const oz = gec.senaryoOzeti(r, S2.ittifaklar)
    console.log(`MC Zafer θ=${th}: ` + oz.partiler.filter(p => p.s).map(p => `${p.id} ${p.s}`).join(' ') + ' | ' + oz.bloklar.map(b => `${b.ad.slice(0, 14)} ${b.s}`).join(', ') + ` | zafer ortanca ${oz.partiler.find(p => p.id === 'zafer').ortanca} (${oz.partiler.find(p => p.id === 'zafer').alt}–${oz.partiler.find(p => p.id === 'zafer').ust})`)
  }
}
fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'cikti', `prototip_motor_${SID}.json`), JSON.stringify(cikti, null, 1))
