// TÜİK MEDAS (https://biruni.tuik.gov.tr/medas/) üzerinden ADNKS/Ulusal Eğitim tablolarını çeker.
// MEDAS bir ZK (JavaScript) uygulaması; doğrudan HTTP ile sorgulanamıyor, bu yüzden başsız Chrome kullanılır.
// Kullanım: node medas_cek.mjs <is.json> <cikti_dizini>
//   is.json: {"konu": "...", "gosterge": "...", "kirilim": ["Yaş Grubu"], "yillar": ["2025"],
//             "duzey": "İlçe Düzeyi", "iller": ["İSTANBUL"], "ad": "dosya_adi"}
// Gerekli: playwright paketi (PLAYWRIGHT_DIR ortam değişkeni ile node_modules/playwright yolu) ve Google Chrome.
import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_DIR || 'playwright');

const is = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = process.argv[3];
const log = (...a) => console.error('[medas]', ...a);
const bekle = (p, ms = 2500) => p.waitForTimeout(ms);

const tarayici = await chromium.launch({ channel: 'chrome', headless: true });
const ctx = await tarayici.newContext({ acceptDownloads: true, locale: 'tr-TR' });
const page = await ctx.newPage();
page.setDefaultTimeout(60000);
const gorunur = (sel) => page.locator(sel).locator('visible=true');
async function durum(etiket) {
  const t = await page.evaluate(() => [...document.querySelectorAll('.z-tabpanel')]
    .filter(p => getComputedStyle(p).display !== 'none')
    .map(p => p.innerText.replace(/\s+/g, ' ').slice(-3000)).join('\n'));
  log(etiket, t);
}
async function ileri() { await gorunur('button:has-text("İleri")').first().click(); await bekle(page, 3500); }

try {
  await page.goto('https://biruni.tuik.gov.tr/medas/?locale=tr', { waitUntil: 'networkidle' });
  await page.locator('select.z-select').first().selectOption({ label: is.konu });
  await bekle(page);
  if (is.altkonu) { await page.locator('select.z-select').nth(1).selectOption({ label: is.altkonu }); await bekle(page); }
  if (is.dur === 'konu') { await durum('konu'); throw new Error('dur'); }
  await page.locator('.z-listcell-content', { hasText: is.gosterge }).first().click();
  await bekle(page);
  if (is.dur === 'kirilim') { log('kirilimlar', await page.locator('.z-groupbox', { hasText: 'Kırılım Seçiniz' }).last().innerHTML()); throw new Error('dur'); }
  const kb = page.locator('.z-groupbox', { hasText: 'Kırılım Seçiniz' }).last();
  if (is.kirilim && is.kirilim.length) {
    for (const k of is.kirilim) {
      const hucre = kb.locator('.z-listcell-content', { hasText: new RegExp('^\\s*' + k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*$') }).first();
      const secili = await hucre.evaluate(e => e.closest('tr').className.includes('selected'));
      if (!secili) { await hucre.click(); await bekle(page, 800); }
    }
    await kb.getByText('Tamam', { exact: true }).click();
    await bekle(page, 3000);
    // her kırılım listesinde <Hepsi> seç
    const hepsi = gorunur('.z-listcell-content:text-is("<Hepsi>")');
    const n = await hepsi.count();
    if (!is.kirilimSec) for (let i = 0; i < n; i++) { await hepsi.nth(i).click(); await bekle(page, 1200); }
    // kirilimSec: {"Kırılım adı": ["değer", ...]} ya da düz liste (tek kırılım)
    if (is.kirilimSec) {
      const ks = Array.isArray(is.kirilimSec) ? { [is.kirilim[0]]: is.kirilimSec } : is.kirilimSec;
      for (const [kad, degerler] of Object.entries(ks)) {
        const kutu = gorunur('.z-groupbox').filter({ has: page.locator('.z-paging, .z-listbox') })
          .filter({ hasText: new RegExp('^\\s*' + kad.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s*/') }).last();
        for (const v of degerler) {
          let el = kutu.locator(`.z-label:text-is("${v}")`).locator('visible=true');
          for (let k = 0; k < 10 && !(await el.count()); k++) {
            await kutu.locator('.z-paging-next').locator('visible=true').first().click(); await bekle(page, 1500);
            el = kutu.locator(`.z-label:text-is("${v}")`).locator('visible=true');
          }
          if (!(await el.count())) throw new Error('kirilim degeri yok: ' + kad + ' / ' + v);
          await el.first().click(); await bekle(page, 700);
        }
      }
    }
    if (is.dur === 'kirilim2') { await durum('kirilim2'); throw new Error('dur'); }
  }
  await page.locator('a[title="Göstergeleri Ekle"]').click();
  await bekle(page, 3000);
  await durum('gostergeler');
  if (is.dur === 'gosterge') throw new Error('dur');
  await ileri();
  // Zaman
  for (const y of is.yillar) {
    const el = gorunur(`.z-listcell-content:text-is("${y}")`);
    if (!(await el.count())) { log('YIL YOK', y); continue; }
    await el.first().click(); await bekle(page, 700);
  }
  await durum('zaman');
  if (is.dur === 'zaman') throw new Error('dur');
  await ileri();
  // Düzey
  const dsel = gorunur(`select.z-select:has(option:text-is("${is.duzey}"))`).first();
  const secenekSay = await dsel.evaluate(e => e.options.length);
  if (secenekSay > 1) { await dsel.selectOption({ label: is.duzey }); await bekle(page, 3000); }
  await durum('duzey-secildi');
  if (is.dur === 'duzey') throw new Error('dur');
  if (!is.iller) {
    const lb = gorunur('.z-listbox:has(.z-listheader-content:has-text("Düzey"))').first();
    await lb.locator('.z-listheader-checkable').first().click();
    await bekle(page, 3000);
  }
  if (is.iller) {
    const ilsel = gorunur('select.z-select:has(option:text-is("ADANA"))').first();
    for (const il of is.iller) {
      await ilsel.selectOption({ label: il }); await bekle(page, 3000);
      await durum('il ' + il);
      const lb = gorunur('.z-listbox:has(.z-listheader-content:has-text("Düzey"))').first();
      await lb.locator('.z-listheader-checkable').first().click();
      await bekle(page, 3000);
    }
  }
  await durum('duzey-son');
  if (is.dur === 'duzey2') throw new Error('dur');
  await gorunur('button:has-text("Rapor Oluştur")').first().click();
  await bekle(page, 8000);
  await durum('rapor');
  const dugmeler = await page.evaluate(() => [...document.querySelectorAll('button, a, img')].filter(b => b.offsetParent !== null)
    .map(b => (b.title || '') + '|' + (b.innerText || '').trim().slice(0, 30) + '|' + ((b.getAttribute('src') || '').split(';')[0])).filter(x => x !== '||').join('\n'));
  log('dugmeler', dugmeler);
  if (is.dur === 'rapor') throw new Error('dur');
  const [indirme] = await Promise.all([
    page.waitForEvent('download', { timeout: 180000 }),
    gorunur('img[src*="csv.png"]').first().click(),
  ]);
  const hedef = path.join(out, (is.ad || 'medas') + '.csv');
  await indirme.saveAs(hedef);
  log('indirildi', hedef, indirme.suggestedFilename());
  const html = await page.content();
  fs.writeFileSync(path.join(out, (is.ad || 'medas') + '_rapor.html'), html);
} catch (e) {
  log('HATA/DUR', e.message);
  fs.writeFileSync(path.join(out, (is.ad || 'medas') + '_hata.html'), await page.content());
} finally {
  await tarayici.close();
}
