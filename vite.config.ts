/// <reference types="vitest/config" />
import fs from 'node:fs'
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
      const site = JSON.parse(fs.readFileSync('site.json', 'utf8')) as { url: string }
      const url = (process.env.SITE_URL ?? site.url).replace(/\/$/, '')
      const gecmis = JSON.parse(fs.readFileSync('public/data/gecmis.json', 'utf8')) as {
        kayitlar: { anketTarihi: string; surum: string }[]
      }
      const son = gecmis.kayitlar.at(-1)
      const surum = son ? `${son.anketTarihi}-${son.surum}` : '0'
      return html.replaceAll('%SITE_URL%', url).replaceAll('%OG_SURUM%', surum)
    },
  }
}

export default defineConfig({
  plugins: [svelte(), paylasimEtiketleri()],
  worker: { format: 'es' },
  test: {
    include: ['src/**/*.test.ts'],
  },
})
