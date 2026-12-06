// Paylaşım önizleme görseli (og:image): public/og.png, 1200 × 630.
// Tahminin en yeni günlük kaydından (public/data/gecmis.json, varsayılan senaryo; partiler, sandalyeler ve %90
// aralıkları) kartı Svelte ile sunucu tarafında
// çizer, başsız Chrome ile ekran görüntüsünü alır. Yeni paket gerektirmez; Chrome yolu CHROME ortam değişkeniyle
// verilebilir (macOS'ta uygulama, Linux'ta google-chrome / chromium aranır).
//
// Kullanım: npm run og

import { execFileSync } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { svelte } from '@sveltejs/vite-plugin-svelte'
import { createServer } from 'vite'

const KOK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')
const CIKTI = path.join(KOK, 'public/og.png')
const G = 1200
const Y = 630

function chromeBul() {
  if (process.env.CHROME) return process.env.CHROME
  const mac = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
  if (fs.existsSync(mac)) return mac
  for (const ad of ['google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser']) {
    try {
      return execFileSync('which', [ad], { encoding: 'utf8' }).trim()
    } catch {
      /* sıradaki */
    }
  }
  throw new Error('Chrome bulunamadı: CHROME ortam değişkeniyle yolunu verin')
}

const gecmis = JSON.parse(fs.readFileSync(path.join(KOK, 'public/data/gecmis.json'), 'utf8'))
const varsayimlar = JSON.parse(fs.readFileSync(path.join(KOK, 'data/varsayimlar/varsayimlar.json'), 'utf8'))
const site = JSON.parse(fs.readFileSync(path.join(KOK, 'site.json'), 'utf8'))
const senaryo = varsayimlar.senaryolar[0]
const kayit = [...gecmis.kayitlar]
  .filter((k) => k.senaryolar[senaryo.id])
  .sort((a, b) => a.anketTarihi.localeCompare(b.anketTarihi) || a.hesapTarihi.localeCompare(b.hesapTarihi))
  .at(-1)
if (!kayit) throw new Error('gecmis.json içinde kayıt yok')
// Aynı anket tarihinde birden çok sürüm varsa en yenisi: surumler.json sırası
const surumler = JSON.parse(fs.readFileSync(path.join(KOK, 'data/surumler/surumler.json'), 'utf8')).surumler.map((s) => s.id)
const enYeni = gecmis.kayitlar
  .filter((k) => k.anketTarihi === kayit.anketTarihi && k.senaryolar[senaryo.id])
  .sort((a, b) => surumler.indexOf(a.surum) - surumler.indexOf(b.surum))
  .at(-1)
const oz = enYeni.senaryolar[senaryo.id]

const server = await createServer({
  configFile: false,
  root: KOK,
  logLevel: 'error',
  appType: 'custom',
  server: { middlewareMode: true, hmr: false },
  plugins: [svelte({ compilerOptions: { css: 'injected' } })],
})
let html
try {
  const { kartCiz } = await server.ssrLoadModule('/src/og/render.ts')
  const { head, body } = kartCiz({
    partiler: oz.partiler,
    ittifaklar: senaryo.ittifaklar,
    alan: new URL(process.env.SITE_URL ?? site.url).host,
  })
  // Tasarım belirteçleri uygulamanın kendi :root bloğundan (tek kaynak)
  const appCss = fs.readFileSync(path.join(KOK, 'src/app.css'), 'utf8')
  const kok = appCss.match(/:root\s*\{[\s\S]*?\n\}/)?.[0]
  if (!kok) throw new Error('app.css :root bloğu bulunamadı')
  const yazi = pathToFileURL(path.join(KOK, 'node_modules/@fontsource-variable/public-sans/index.css')).href
  html = `<!doctype html><html lang="tr"><head><meta charset="utf-8">
<link rel="stylesheet" href="${yazi}">
<style>${kok}
*,*::before,*::after{box-sizing:border-box} body{margin:0} p{margin:0}</style>
${head}</head><body>${body}</body></html>`
} finally {
  await server.close()
}

const dizin = fs.mkdtempSync(path.join(os.tmpdir(), 'altiyuz-og-'))
const sayfa = path.join(dizin, 'kart.html')
fs.writeFileSync(sayfa, html)
execFileSync(chromeBul(), [
  '--headless=new',
  '--disable-gpu',
  '--hide-scrollbars',
  '--no-first-run',
  '--no-default-browser-check',
  `--user-data-dir=${path.join(dizin, 'profil')}`,
  '--force-device-scale-factor=1',
  `--window-size=${G},${Y}`,
  '--virtual-time-budget=3000',
  `--screenshot=${CIKTI}`,
  pathToFileURL(sayfa).href,
], { stdio: 'pipe' })
fs.rmSync(dizin, { recursive: true, force: true })

const png = fs.readFileSync(CIKTI)
const [g, y] = [png.readUInt32BE(16), png.readUInt32BE(20)]
if (g !== G || y !== Y) throw new Error(`og.png boyutu ${g}×${y}, beklenen ${G}×${Y}`)
console.log(`yazıldı: public/og.png (${g}×${y}, ${Math.round(png.length / 1024)} KB) · ${enYeni.anketTarihi} / ${enYeni.surum} · senaryo ${senaryo.id}`)
