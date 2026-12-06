/// <reference types="vitest/config" />
import crypto from 'node:crypto'
import fs from 'node:fs'
import path from 'node:path'
import { svelte } from '@sveltejs/vite-plugin-svelte'
import { defineConfig, type Plugin } from 'vite'

/**
 * index.html'deki paylaşım etiketleri: %SITE_URL% (site.json ya da SITE_URL ortam değişkeni; Twitter ve Facebook tam
 * adres ister) ve %OG_SURUM% (og.png'nin önbellek anahtarı: en yeni tahmin kaydının anket tarihi ve sürümü, görsel
 * her güncellemede yeni adresle istenir).
 */
function paylasimEtiketleri(): Plugin {
  return {
    name: 'altiyuz-paylasim-etiketleri',
    transformIndexHtml(html) {
      const url = siteUrl()
      const gecmis = JSON.parse(fs.readFileSync('public/data/gecmis.json', 'utf8')) as {
        kayitlar: { anketTarihi: string; surum: string }[]
      }
      const son = gecmis.kayitlar.at(-1)
      const surum = son ? `${son.anketTarihi}-${son.surum}` : '0'
      return html.replaceAll('%SITE_URL%', url).replaceAll('%OG_SURUM%', surum)
    },
  }
}

/** Umami (analitik.geribesleme.com) yalnız üretim derlemesinde; data-domains başka adreslerden (önizleme, yerel) sayım yapmaz */
const UMAMI = {
  betik: 'https://analitik.geribesleme.com/script.js',
  site: '8c632adb-b91f-44c7-a6e1-5db563aabc30',
}
/**
 * Cloudflare Web Analytics (çerezsiz). Otomatik ekleme Workers yanıtlarında çalışmadığı için betik elle eklenir;
 * anahtar herkese açıktır. spa: false: senaryo linki sürgüyle değiştikçe sayfa görüntülemesi sayılmasın.
 */
const CF_ANALITIK = { betik: 'https://static.cloudflareinsights.com/beacon.min.js', anahtar: '790c694c85ef432f9d1c6e9948052429' }

function analitik(): Plugin {
  return {
    name: 'altiyuz-analitik',
    apply: 'build',
    transformIndexHtml() {
      const host = new URL(siteUrl()).host
      return [
        {
          tag: 'script',
          attrs: {
            defer: true,
            src: UMAMI.betik,
            'data-website-id': UMAMI.site,
            'data-domains': host,
            // Sorgu dizesi (senaryo linki) her sürgü oynadığında değişir; sayfa görüntülemesi saymasın
            'data-exclude-search': 'true',
          },
          injectTo: 'head',
        },
        {
          tag: 'script',
          attrs: {
            defer: true,
            src: CF_ANALITIK.betik,
            'data-cf-beacon': JSON.stringify({ token: CF_ANALITIK.anahtar, spa: false }),
          },
          injectTo: 'head',
        },
      ]
    },
  }
}

/**
 * dist/_headers'taki CSP'ye index.html'deki satır içi betiklerin (tema seçimi) sha256 özetlerini yazar; betik
 * değişince özet kendiliğinden güncellenir.
 */
function guvenlikBasliklari(): Plugin {
  let cikti = 'dist'
  return {
    name: 'altiyuz-guvenlik-basliklari',
    apply: 'build',
    configResolved(c) {
      cikti = path.resolve(c.root, c.build.outDir)
    },
    closeBundle() {
      const html = fs.readFileSync(path.join(cikti, 'index.html'), 'utf8')
      const ozetler = [...html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)].map(
        (m) => `'sha256-${crypto.createHash('sha256').update(m[1]).digest('base64')}'`,
      )
      const dosya = path.join(cikti, '_headers')
      const basliklar = fs.readFileSync(dosya, 'utf8')
      if (!basliklar.includes('%SATIR_ICI_BETIKLER%')) throw new Error('_headers: %SATIR_ICI_BETIKLER% bulunamadı')
      fs.writeFileSync(dosya, basliklar.replaceAll('%SATIR_ICI_BETIKLER%', ozetler.join(' ')))
    },
  }
}

function siteUrl(): string {
  const site = JSON.parse(fs.readFileSync('site.json', 'utf8')) as { url: string }
  return (process.env.SITE_URL ?? site.url).replace(/\/$/, '')
}

export default defineConfig({
  plugins: [svelte(), paylasimEtiketleri(), analitik(), guvenlikBasliklari()],
  worker: { format: 'es' },
  test: {
    include: ['src/**/*.test.ts'],
  },
})
