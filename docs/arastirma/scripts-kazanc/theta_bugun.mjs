// Bugünkü senaryoda kazananlara θ'nın etkisi (merkez hesap + Monte Carlo uzlaşı meclisi).
// Kullanım (repo kökünden): node docs/arastirma/scripts-kazanc/theta_bugun.mjs
import fs from 'node:fs'
import path from 'node:path'
const KOK = process.cwd()
const { runnerImport } = await import(path.join(KOK, 'node_modules/vite/dist/node/index.js'))
const y = async (g) => (await runnerImport(path.join(KOK, g), { configFile: false, root: KOK, logLevel: 'error' })).module
const [kur, taban, proj, mc, gec] = await Promise.all(
  ['src/lib/projeksiyonKur.ts', 'src/engine/taban.ts', 'src/engine/projeksiyon.ts', 'src/engine/montecarlo.ts', 'src/lib/gecmis.ts'].map(y),
)
const veri = JSON.parse(fs.readFileSync('public/data/bolgeler.json', 'utf8'))
const t = taban.tabanHazirla(veri)
const ad = veri.bolgeler.map((b) => b.ad)
const ornek = [['yep', ['İzmir II', 'Muğla', 'Ankara I', 'Konya', 'Şanlıurfa', 'Diyarbakır']], ['bbp', ['Sivas', 'Yozgat', 'İzmir I']], ['chp', ['Tunceli', 'İzmir II', 'Diyarbakır']]]
const varyant = {
  'v2.1 (bugün)': {},
  'YENİ, CHP, YRP, BBP 0,5': { yep: 0.5, chp: 0.5, yrp: 0.5, bbp: 0.5 },
  'Yalnız YRP, BBP 0,5': { yrp: 0.5, bbp: 0.5 },
  'YENİ 0,5': { yep: 0.5 },
}
for (const sid of ['a', 'b']) {
  console.log(`\n== Senaryo ${sid.toUpperCase()}`)
  for (const [vad, th] of Object.entries(varyant)) {
    const g = kur.projeksiyonGirdisi(sid)
    const S = { ...g.senaryo, partiler: g.senaryo.partiler.map((p) => (p.id in th ? { ...p, theta: th[p.id] } : p)) }
    const m = proj.hesapla(S, t)
    const K = m.partiler.length
    const r = mc.simuleEt(S, t, g.secenek)
    const oz = gec.senaryoOzeti(r, S.ittifaklar)
    const merkez = m.partiler.map((id, k) => `${id} ${m.sandalye[k]}`).filter((x) => !x.endsWith(' 0')).join(' ')
    console.log(`\n${vad}\n  merkez: ${merkez}\n  uzlaşı: ${oz.partiler.filter((p) => p.s).map((p) => `${p.id} ${p.s}`).join(' ')}\n  bloklar: ${oz.bloklar.map((b) => `${b.ad.replace(/ İttifakı$/, '')} ${b.s} (${b.alt}–${b.ust})`).join(' | ')}`)
    if (sid === 'a')
      for (const [p, bl] of ornek) {
        const k = m.partiler.indexOf(p)
        console.log(`  ${p}: ` + bl.map((n) => `${n} ${(m.bolgePay[ad.indexOf(n) * K + k] * 100).toFixed(1)}`).join(' | '))
      }
  }
}
