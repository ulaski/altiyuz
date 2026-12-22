<script lang="ts">
  /**
   * Tahminin geçmişi ve model sürümleri. Kayıtlar `public/data/gecmis.json`'dan (bölüm görünür olunca yüklenir),
   * sürümler `data/surumler/surumler.json`'dan. Çizelge seçili senaryonun blok sandalyelerini anket tarihine göre
   * çizer: çizgi o gün gösterilen sayı (v2'den beri uzlaşı meclisi, öncesinde temsilî tur), gölge seçili bloğun %90 aralığı, kesikli dikey çizgi sürüm
   * değişimi. Bir güne gelince ya da dokununca (klavyede ok tuşları) o günün özeti açılır. Olasılık yüzdesi yok.
   */
  import { onMount } from 'svelte'
  import { acilinca, birKez } from '../../lib/analitik'
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { blokFarklari, GUNCEL_SURUM, SURUMLER, surumEtkisi, type GecmisDosyasi, type GecmisKaydi } from '../../lib/gecmis'
  import { ittifakGoster, partiKisa } from '../../lib/gorunum'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { gecmisYukle } from '../../lib/veri'

  let kok: HTMLElement
  let dosya = $state.raw<GecmisDosyasi | null>(null)
  let hata = $state(false)

  onMount(() => {
    const yukle = () =>
      gecmisYukle()
        .then((d) => (dosya = d))
        .catch(() => (hata = true))
    if (!('IntersectionObserver' in window)) {
      yukle()
      return
    }
    const io = new IntersectionObserver(
      (g) => {
        if (g.some((x) => x.isIntersecting)) {
          io.disconnect()
          yukle()
        }
      },
      { rootMargin: '600px 0px' },
    )
    io.observe(kok)
    return () => io.disconnect()
  })

  const sn = $derived(durum.senaryoId)
  /** Her anket tarihi için en yeni sürümün kaydı, seçili senaryoyu içerenler */
  const gunler = $derived.by((): GecmisKaydi[] => {
    if (!dosya) return []
    const m = new Map<string, GecmisKaydi>()
    for (const k of dosya.kayitlar) if (k.senaryolar[sn]) m.set(k.anketTarihi, k)
    return [...m.values()]
  })
  const N = $derived(gunler.length)
  let secili = $state<number | null>(null)
  const gun = $derived(N ? gunler[Math.min(secili ?? N - 1, N - 1)] : null)
  const gunS = $derived(gun?.senaryolar[sn] ?? null)

  // ---------- çizelge ----------
  const G = 600
  let genislik = $state(G)
  const olcek = $derived(G / Math.max(200, genislik))
  /** Dar ekranda SVG küçülür; yükseklik ölçekle artar ki çizim telefonda da okunur boyda kalsın */
  const H = $derived(60 + 140 * olcek)
  const UST = $derived(12 * olcek)
  const SOL = $derived(30 * olcek)
  const SAG = $derived(12 * olcek)
  const EKSEN = $derived(8 + 14 * olcek)
  const W = $derived(G - SOL - SAG)

  const zaman = $derived(gunler.map((k) => Date.parse(k.anketTarihi)))
  const x = (i: number) =>
    N > 1 ? SOL + ((zaman[i] - zaman[0]) / Math.max(1, zaman[N - 1] - zaman[0])) * W : SOL + W / 2

  /** Bloklar: son günün sırasıyla, daha önce görülüp sonra kaybolanlar sonda */
  const bloklar = $derived.by(() => {
    const sira = new Map<string, { id: string; ad: string; partiler: string[] }>()
    for (let i = N - 1; i >= 0; i--)
      for (const b of gunler[i].senaryolar[sn].bloklar) if (!sira.has(b.id)) sira.set(b.id, b)
    return [...sira.values()]
  })
  let bantId = $state<string | null>(null)
  const bant = $derived(bantId && bloklar.some((b) => b.id === bantId) ? bantId : (bloklar[0]?.id ?? null))

  const yUst = $derived.by(() => {
    let m = 360
    for (const k of gunler) for (const b of k.senaryolar[sn].bloklar) m = Math.max(m, b.ust)
    return Math.min(600, Math.ceil((m + 10) / 50) * 50)
  })
  const y = (v: number) => UST + (1 - v / yUst) * H
  /** 300 yerine 301 çizgisi eksende kalın etiketle */
  const izgara = $derived(Array.from({ length: Math.floor(yUst / 100) + 1 }, (_, i) => i * 100).filter((v) => v !== 300))

  function seri(id: string) {
    const out: { i: number; s: number; alt: number; ust: number }[] = []
    gunler.forEach((k, i) => {
      const b = k.senaryolar[sn].bloklar.find((q) => q.id === id)
      if (b) out.push({ i, s: b.s, alt: b.alt, ust: b.ust })
    })
    return out
  }
  const cizgi = (n: ReturnType<typeof seri>) => n.map((p, k) => `${k ? 'L' : 'M'}${x(p.i).toFixed(1)},${y(p.s).toFixed(1)}`).join('')
  const alan = (n: ReturnType<typeof seri>) =>
    n.length < 2
      ? ''
      : n.map((p, k) => `${k ? 'L' : 'M'}${x(p.i).toFixed(1)},${y(p.ust).toFixed(1)}`).join('') +
        [...n].reverse().map((p) => `L${x(p.i).toFixed(1)},${y(p.alt).toFixed(1)}`).join('') +
        'Z'

  /** Sürüm değişimleri: bir önceki çizilen günden farklı sürüm */
  const degisimler = $derived(
    gunler.map((k, i) => ({ i, surum: k.surum })).filter((d, i) => i > 0 && gunler[i - 1].surum !== d.surum),
  )

  const yerel = $derived(ceviri.dil === 'tr' ? 'tr-TR' : 'en-GB')
  const kisaTarih = (iso: string) =>
    new Date(iso).toLocaleDateString(yerel, { day: 'numeric', month: 'short', timeZone: 'UTC' })

  function imlecGuncelle(e: PointerEvent & { currentTarget: SVGSVGElement }) {
    if (N < 2) return
    const r = e.currentTarget.getBoundingClientRect()
    const vx = ((e.clientX - r.left) / r.width) * G
    let en = 0
    for (let i = 1; i < N; i++) if (Math.abs(x(i) - vx) < Math.abs(x(en) - vx)) en = i
    secili = en
  }

  function tus(e: KeyboardEvent) {
    if (N < 2) return
    const i = secili ?? N - 1
    if (e.key === 'ArrowLeft') secili = Math.max(0, i - 1)
    else if (e.key === 'ArrowRight') secili = Math.min(N - 1, i + 1)
    else if (e.key === 'Home') secili = 0
    else if (e.key === 'End') secili = N - 1
    else return
    e.preventDefault()
  }

  const renk = (b: { partiler: string[] }) => partiHaritasi[b.partiler[0]]?.renk ?? '#999'
  const blokAd = (b: { id: string; ad: string; partiler: string[] }) =>
    b.partiler.length === 1 && b.id === b.partiler[0] ? partiKisa(b.id) : ittifakGoster(b.ad, true)
  const surumMetni = (s: (typeof SURUMLER)[number]) => (ceviri.dil === 'en' ? s.en : s)
</script>

<section class="gecmis" id="gecmis" aria-labelledby="gecmis-baslik" bind:this={kok}>
  <h2 id="gecmis-baslik" class="bolum-baslik">{t('gecmis.baslik')}</h2>
  <p class="bolum-aciklama">{t('gecmis.aciklama')}</p>

  {#if hata}
    <p class="not">{t('gecmis.hata')}</p>
  {:else if !dosya}
    <p class="not">{t('gecmis.yukleniyor')}</p>
  {:else if gun && gunS}
    {#if N < 2}
      <p class="bos">{t('gecmis.bos', { tarih: ceviri.tarih(gunler[0].anketTarihi) })}</p>
    {:else}
      <div class="lejant" role="group" aria-label={t('gecmis.baslik')}>
        {#each bloklar as b (b.id)}
          <button
            aria-pressed={bant === b.id}
            aria-label={t('gecmis.bantSec', { ad: blokAd(b) })}
            onclick={() => ((bantId = b.id), birKez('gecmis:bant', 'gecmis', { bolum: 'bant' }))}
          >
            <i style:background={renk(b)}></i>{blokAd(b)}
          </button>
        {/each}
      </div>
      <div class="cerceve">
        <!-- Günler arasında gezinen kaydırıcı: değer metni seçili günün tarihi, özet aşağıda aria-live ile okunur -->
        <svg
          bind:clientWidth={genislik}
          style:--olcek={olcek}
          viewBox="0 0 {G} {UST + H + EKSEN}"
          role="slider"
          tabindex="0"
          aria-label={t('gecmis.cizelge')}
          aria-valuemin={0}
          aria-valuemax={N - 1}
          aria-valuenow={secili ?? N - 1}
          aria-valuetext={ceviri.tarih(gun.anketTarihi)}
          onpointermove={imlecGuncelle}
          onpointerdown={imlecGuncelle}
          onkeydown={tus}
        >
          {#each izgara as v (v)}
            <line x1={SOL} x2={G - SAG} y1={y(v)} y2={y(v)} class="izgara" class:taban={v === 0} />
            <text x={SOL - 5 * olcek} y={y(v)} dy="0.35em" text-anchor="end" class="eksen">{v}</text>
          {/each}
          <line x1={SOL} x2={G - SAG} y1={y(301)} y2={y(301)} class="esik" />
          <text x={SOL - 5 * olcek} y={y(301)} dy="0.35em" text-anchor="end" class="eksen esik-etiket">301</text>

          {#each degisimler as d (d.i)}
            <line x1={x(d.i)} x2={x(d.i)} y1={UST} y2={UST + H} class="surum" />
            <text x={x(d.i) + 3 * olcek} y={UST + 9 * olcek} class="eksen surum-etiket">{d.surum}</text>
          {/each}

          {#if bant}
            {@const b = bloklar.find((q) => q.id === bant)}
            {#if b}<path d={alan(seri(b.id))} fill={renk(b)} class="bant" />{/if}
          {/if}

          {#each [...bloklar].reverse() as b (b.id)}
            {@const n = seri(b.id)}
            <path d={cizgi(n)} stroke={renk(b)} class="cizgi" class:sonuk={bant !== null && bant !== b.id} />
            {#if N <= 40}
              {#each n as p (p.i)}
                <circle cx={x(p.i)} cy={y(p.s)} r={2.5 * olcek} fill={renk(b)} class="nokta" />
              {/each}
            {/if}
          {/each}

          {#if secili !== null}
            <line x1={x(secili)} x2={x(secili)} y1={UST} y2={UST + H} class="imlec" />
          {/if}

          <text x={x(0)} y={UST + H + 4 + 12 * olcek} text-anchor="start" class="eksen">{kisaTarih(gunler[0].anketTarihi)}</text>
          <text x={x(N - 1)} y={UST + H + 4 + 12 * olcek} text-anchor="end" class="eksen">{kisaTarih(gunler[N - 1].anketTarihi)}</text>
        </svg>
      </div>
    {/if}

    <div class="gun" aria-live="polite">
      <p class="gun-baslik">{t('gecmis.gun', { tarih: ceviri.tarih(gun.anketTarihi), surum: gun.surum })}</p>
      <ul class="gun-bloklar">
        {#each gunS.bloklar as b (b.id)}
          <li>
            <i style:background={renk(b)}></i>
            <span>{blokAd(b)}</span>
            <b>{b.s}</b>
            <span class="aralik">{b.alt}–{b.ust}</span>
          </li>
        {/each}
      </ul>
      <p class="gun-partiler">
        <span class="etiket">{t('gecmis.partiler')}:</span>
        {gunS.partiler
          .filter((p) => p.s > 0 || p.ust > 0)
          .sort((a, b) => b.s - a.s)
          .map((p) => `${partiKisa(p.id)} ${p.s} (${p.alt}–${p.ust})`)
          .join(' · ')}
      </p>
    </div>

    {#if N >= 2}
      <details class="tablo">
        <summary onclick={acilinca('gecmis', { bolum: 'tablo' })}>{t('gecmis.tablo')}</summary>
        <div class="kaydir">
          <table>
            <thead>
              <tr>
                <th scope="col">{t('gecmis.tarihSutun')}</th>
                <th scope="col">{t('gecmis.surumSutun')}</th>
                {#each bloklar as b (b.id)}<th scope="col" class="sayi">{blokAd(b)}</th>{/each}
              </tr>
            </thead>
            <tbody>
              {#each [...gunler].reverse() as k (k.anketTarihi)}
                <tr>
                  <th scope="row">{ceviri.tarih(k.anketTarihi)}</th>
                  <td>{k.surum}</td>
                  {#each bloklar as b (b.id)}
                    {@const q = k.senaryolar[sn].bloklar.find((z) => z.id === b.id)}
                    <td class="sayi">{q ? `${q.s} (${q.alt}–${q.ust})` : '–'}</td>
                  {/each}
                </tr>
              {/each}
            </tbody>
          </table>
        </div>
      </details>
    {/if}
  {/if}

  <h3>{t('gecmis.surumler')}</h3>
  <ul class="surumler">
    {#each [...SURUMLER].reverse() as s (s.id)}
      {@const m = surumMetni(s)}
      {@const e = dosya ? surumEtkisi(dosya.kayitlar, s.id) : null}
      <li>
        <details open={s.id === GUNCEL_SURUM.id && SURUMLER.length > 1}>
          <summary onclick={acilinca('gecmis', { bolum: 'surum', surum: s.id })}>
            <span><b>{s.id}</b> · {m.baslik}</span>
            <span class="tarih">{ceviri.tarih(s.tarih)}{s.id === GUNCEL_SURUM.id ? ` · ${t('gecmis.guncel')}` : ''}</span>
          </summary>
          <div class="govde">
            <ul class="ne">
              {#each m.ne as x (x)}<li>{x}</li>{/each}
            </ul>
            <p><b>{t('gecmis.neden')}</b> {m.neden}</p>
            {#if SURUMLER[0].id === s.id}
              <p>{t('gecmis.etkiIlk')}</p>
            {:else if !e}
              <p>{t('gecmis.etkiKayitYok')}</p>
            {:else}
              {@const f = blokFarklari(e, sn)}
              <p>
                <b>
                  {e.ayniAnket
                    ? t('gecmis.etki', { tarih: ceviri.tarih(e.sonraki.anketTarihi) })
                    : t('gecmis.etkiFarkli', { once: ceviri.tarih(e.onceki.anketTarihi), sonra: ceviri.tarih(e.sonraki.anketTarihi) })}
                </b>
                {f.length
                  ? f.map((q) => `${ittifakGoster(q.ad, true)} ${q.once === null ? `${q.sonra} (${t('gecmis.etkiYeni')})` : `${q.once} → ${q.sonra}`}`).join(', ')
                  : t('gecmis.etkiYok')}
              </p>
            {/if}
          </div>
        </details>
      </li>
    {/each}
  </ul>
</section>

<style>
  .gecmis {
    display: grid;
    /* Geniş tablo bölümü genişletmesin: tablo kendi kabında kayar */
    grid-template-columns: minmax(0, 1fr);
    gap: 8px;
  }

  .not,
  .bos {
    font-size: var(--t-13);
    color: var(--ikincil);
  }

  .lejant {
    display: flex;
    flex-wrap: wrap;
    gap: 4px 6px;
  }

  .lejant button {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    min-height: 32px;
    padding: 2px 10px;
    border: 1px solid var(--cizgi);
    border-radius: 999px;
    background: none;
    font-size: var(--t-12);
    font-weight: 600;
    color: var(--ikincil);
  }

  .lejant button[aria-pressed='true'] {
    border-color: var(--cizgi-guclu);
    background: var(--yuzey-2);
    color: var(--murekkep);
  }

  .lejant i,
  .gun-bloklar i {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex: none;
  }

  .cerceve {
    position: relative;
  }

  svg {
    display: block;
    width: 100%;
    height: auto;
    touch-action: pan-y;
    overflow: visible;
  }

  svg:focus-visible {
    outline: 2px solid var(--odak);
    outline-offset: 4px;
    border-radius: 4px;
  }

  .izgara {
    stroke: var(--cizgi);
    stroke-width: calc(1px * var(--olcek));
  }

  .izgara.taban {
    stroke: var(--cizgi-guclu);
  }

  .eksen {
    font-size: calc(var(--t-12) * var(--olcek));
    fill: var(--ikincil);
    font-variant-numeric: tabular-nums;
  }

  .esik {
    stroke: var(--murekkep);
    stroke-width: calc(1.5px * var(--olcek));
  }

  .esik-etiket {
    fill: var(--murekkep);
    font-weight: 700;
  }

  .surum {
    stroke: var(--ikincil);
    stroke-width: calc(1px * var(--olcek));
    stroke-dasharray: calc(3px * var(--olcek)) calc(3px * var(--olcek));
  }

  .surum-etiket {
    font-weight: 650;
  }

  .bant {
    opacity: 0.16;
  }

  .cizgi {
    fill: none;
    stroke-width: calc(2px * var(--olcek));
    stroke-linejoin: round;
    stroke-linecap: round;
    transition: opacity 200ms var(--ease);
  }

  .cizgi.sonuk {
    opacity: 0.55;
  }

  .nokta {
    stroke: var(--zemin);
    stroke-width: calc(1px * var(--olcek));
  }

  .imlec {
    stroke: var(--murekkep);
    stroke-width: calc(1px * var(--olcek));
  }

  .gun {
    display: grid;
    gap: 6px;
    padding: 10px 12px;
    border: 1px solid var(--cizgi);
    border-radius: var(--r-m, 10px);
  }

  .gun-baslik {
    font-size: var(--t-12);
    font-weight: 650;
    color: var(--ikincil);
  }

  .gun-bloklar {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 2px 14px;
    font-size: var(--t-13);
    font-weight: 600;
  }

  .gun-bloklar li {
    display: flex;
    align-items: center;
    gap: 5px;
  }

  .gun-bloklar b {
    font-weight: 780;
    font-variant-numeric: tabular-nums;
  }

  .aralik {
    font-size: var(--t-12);
    font-weight: 500;
    color: var(--ikincil);
    font-variant-numeric: tabular-nums;
  }

  .gun-partiler {
    font-size: var(--t-12);
    line-height: 1.5;
    color: var(--ikincil);
  }

  .gun-partiler .etiket {
    font-weight: 650;
  }

  .tablo summary,
  .surumler summary {
    cursor: pointer;
  }

  .tablo summary {
    font-size: var(--t-13);
    font-weight: 600;
    min-height: 32px;
    display: flex;
    align-items: center;
  }

  .kaydir {
    overflow-x: auto;
  }

  table {
    border-collapse: collapse;
    font-size: var(--t-12);
    width: 100%;
  }

  th,
  td {
    padding: 4px 8px 4px 0;
    text-align: left;
    border-bottom: 1px solid var(--cizgi);
    white-space: nowrap;
  }

  thead th {
    color: var(--ikincil);
    font-weight: 650;
  }

  tbody th {
    font-weight: 600;
  }

  .sayi {
    text-align: right;
    font-variant-numeric: tabular-nums;
  }

  h3 {
    margin-top: 8px;
    font-size: var(--t-12);
    font-weight: 650;
    color: var(--ikincil);
  }

  .surumler {
    list-style: none;
    margin: 0;
    padding: 0;
    border-top: 1px solid var(--cizgi);
  }

  .surumler > li {
    border-bottom: 1px solid var(--cizgi);
  }

  .surumler summary {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    flex-wrap: wrap;
    gap: 4px 12px;
    min-height: 44px;
    padding: 10px 0;
    font-size: var(--t-15);
    font-weight: 600;
  }

  .surumler summary b {
    font-weight: 780;
  }

  .surumler .tarih {
    font-size: var(--t-12);
    font-weight: 500;
    color: var(--ikincil);
  }

  summary:focus-visible {
    outline: 2px solid var(--odak);
    outline-offset: 2px;
  }

  .govde {
    display: grid;
    gap: 6px;
    padding: 0 0 12px;
    font-size: var(--t-13);
    line-height: 1.45;
    max-width: 72ch;
  }

  .ne {
    margin: 0;
    padding-left: 18px;
  }

  .govde b {
    font-weight: 650;
  }

  @media (pointer: coarse) {
    .lejant button,
    .tablo summary {
      min-height: 44px;
    }
  }
</style>
