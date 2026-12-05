<script lang="ts">
  /**
   * Anket ortalamasının günlük seyri (yapısal kırılmadan bugüne). Her parti bir çizgi; bir parti seçilince
   * ±1 standart sapma bandı ve o partinin ham anketleri görünür. İmleçle o günün değerleri okunur.
   */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { partiKisa } from '../../lib/gorunum'

  const a = $derived(durum.anketler)

  const G = 600
  const Y = 380
  let genislik = $state(G)
  /** SVG ölçeklense de yazılar ekranda sabit boyutta kalsın */
  const olcek = $derived(G / Math.max(200, genislik))
  const UST = $derived(8 * olcek)
  const SAG = $derived(98 * olcek)
  const SOL = $derived(22 * olcek)
  const ALT = $derived(8 + 14 * olcek)
  const GUN = 86_400_000

  let odak = $state<string | null>(null)
  let imlec = $state<number | null>(null)

  const bas = $derived(a ? Date.parse(a.seri.baslangic) : 0)
  const seriler = $derived(
    a
      ? Object.entries(a.seri.partiler)
          .map(([id, v]) => ({ id, o: v.o, s: v.s, son: v.o[v.o.length - 1] }))
          .sort((x, y) => y.son - x.son)
      : [],
  )
  const N = $derived(seriler[0]?.o.length ?? 0)
  const ymax = $derived(
    Math.max(10, Math.ceil((Math.max(0, ...seriler.flatMap((s) => s.o)) + 2) / 5) * 5),
  )
  const cizimG = $derived(G - SAG)
  const cizimW = $derived(cizimG - SOL)

  const x = (i: number) => SOL + (N > 1 ? (i / (N - 1)) * cizimW : 0)
  const y = (v: number) => UST + (1 - v / ymax) * (Y - UST)

  const cizgi = (o: number[]) => o.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join('')
  const bant = (o: number[], s: number[]) => {
    const ust = o.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(v + s[i]).toFixed(1)}`).join('')
    const alt = o
      .map((v, i) => [i, v] as const)
      .reverse()
      .map(([i, v]) => `L${x(i).toFixed(1)},${y(Math.max(0, v - s[i])).toFixed(1)}`)
      .join('')
    return ust + alt + 'Z'
  }

  /** Sağ uç etiketleri: çizginin bittiği yükseklikte, üst üste binmeyecek kadar aralıklı */
  const etiketler = $derived.by(() => {
    const ara = 13 * olcek
    const e = seriler.map((s) => ({ id: s.id, son: s.son, y0: y(s.son), y: y(s.son) })).sort((p, q) => p.y0 - q.y0)
    for (let k = 1; k < e.length; k++) e[k].y = Math.max(e[k].y, e[k - 1].y + ara)
    const enAlt = Y - 2
    if (e.length && e[e.length - 1].y > enAlt) {
      e[e.length - 1].y = enAlt
      for (let k = e.length - 2; k >= 0; k--) e[k].y = Math.min(e[k].y, e[k + 1].y - ara)
    }
    return e
  })

  /** Ham anketler, odaktaki parti için: x = saha çalışmasının orta günü */
  const noktalar = $derived.by(() => {
    if (!a || !odak) return []
    const p = odak
    return a.anketler
      .map((q) => ({ i: (Date.parse(q.tarih) - bas) / GUN, v: q.oylar[p] }))
      .filter((q) => q.i >= 0 && q.i <= N - 1 && q.v !== undefined)
  })

  const aylar = $derived.by(() => {
    if (!N) return []
    const out: { i: number; ad: string }[] = []
    const d = new Date(bas)
    d.setUTCDate(1)
    d.setUTCMonth(d.getUTCMonth() + 1)
    const yerel = ceviri.dil === 'tr' ? 'tr-TR' : 'en-GB'
    while (true) {
      const i = Math.round((d.getTime() - bas) / GUN)
      if (i > N - 1) break
      out.push({ i, ad: d.toLocaleDateString(yerel, { month: 'short', timeZone: 'UTC' }) })
      d.setUTCMonth(d.getUTCMonth() + 1)
    }
    return out
  })

  const izgara = $derived([0, 10, 20, 30, 40, 50].filter((v) => v < ymax))

  function gunTarihi(i: number) {
    return new Date(bas + i * GUN).toLocaleDateString(ceviri.dil === 'tr' ? 'tr-TR' : 'en-GB', {
      day: 'numeric',
      month: 'long',
      timeZone: 'UTC',
    })
  }

  function imlecGuncelle(e: PointerEvent & { currentTarget: SVGSVGElement }) {
    if (!N) return
    const r = e.currentTarget.getBoundingClientRect()
    const vx = ((e.clientX - r.left) / r.width) * G
    imlec = Math.max(0, Math.min(N - 1, Math.round(((vx - SOL) / cizimW) * (N - 1))))
  }

  const imlecDegerleri = $derived(
    imlec === null ? [] : seriler.map((s) => ({ id: s.id, v: s.o[imlec!] })).sort((p, q) => q.v - p.v),
  )
  const ipucuSolda = $derived(imlec !== null && x(imlec) > SOL + cizimW * 0.55)

  const aciklama = $derived(
    seriler.map((s) => `${partiKisa(s.id)} ${ceviri.yuzdeEtiket(s.son / 100, 1)}`).join(', '),
  )

  const yp = (v: number) => ceviri.yuzdeEtiket(v / 100, 1)
</script>

{#if a && N > 1}
  <section class="egilim" aria-labelledby="egilim-baslik">
    <h2 id="egilim-baslik" class="bolum-baslik">{t('anket.baslik')}</h2>
    <p class="bolum-aciklama">
      {t('anket.aciklama', { anket: a.anketSayisi, sirket: a.sirketSayisi, kirilma: ceviri.tarih(a.kirilma) })}
    </p>

    <div class="lejant" role="group" aria-label={t('anket.odakla')}>
      {#each seriler as s (s.id)}
        <button
          type="button"
          aria-pressed={odak === s.id}
          class:sonuk={odak !== null && odak !== s.id}
          onclick={() => (odak = odak === s.id ? null : s.id)}
        >
          <i style:background={partiHaritasi[s.id]?.renk}></i>{partiKisa(s.id)}
        </button>
      {/each}
    </div>

    <div class="cerceve">
      <svg
        bind:clientWidth={genislik}
        style:--olcek={olcek}
        viewBox="0 0 {G} {Y + ALT}"
        role="img"
        aria-label={t('anket.ozet', { tarih: ceviri.tarih(a.tarih), degerler: aciklama })}
        onpointermove={imlecGuncelle}
        onpointerdown={imlecGuncelle}
        onpointerleave={() => (imlec = null)}
      >
        {#each izgara as v (v)}
          <line x1={SOL} x2={cizimG} y1={y(v)} y2={y(v)} class:taban={v === 0} class="izgara" />
          <text x={SOL - 5 * olcek} y={y(v)} dy="0.35em" text-anchor="end" class="eksen">{v}</text>
        {/each}
        <line x1={SOL} x2={cizimG} y1={y(7)} y2={y(7)} class="baraj" />
        <text x={cizimG - 2} y={y(7) - 4 * olcek} text-anchor="end" class="eksen baraj-etiket">{t('anket.baraj')}</text>

        {#each aylar as m (m.i)}
          <line x1={x(m.i)} x2={x(m.i)} y1={Y} y2={Y + 4 * olcek} class="izgara" />
          <text x={x(m.i)} y={Y + 4 + 12 * olcek} text-anchor="middle" class="eksen">{m.ad}</text>
        {/each}

        {#if odak}
          {@const s = seriler.find((q) => q.id === odak)}
          {#if s}
            <path d={bant(s.o, s.s)} fill={partiHaritasi[s.id]?.renk} class="bant" />
          {/if}
          {#each noktalar as q, k (k)}
            <circle cx={x(q.i)} cy={y(q.v)} r={3 * olcek} fill={partiHaritasi[odak]?.renk} class="nokta" />
          {/each}
        {/if}

        {#each [...seriler].reverse() as s (s.id)}
          <path
            d={cizgi(s.o)}
            stroke={partiHaritasi[s.id]?.renk}
            class="cizgi"
            class:sonuk={odak !== null && odak !== s.id}
            class:odak={odak === s.id}
          />
        {/each}

        {#each etiketler as e (e.id)}
          <g class="etiket" class:sonuk={odak !== null && odak !== e.id}>
            {#if Math.abs(e.y - e.y0) > 2}
              <line x1={cizimG + 1} x2={cizimG + 5 * olcek} y1={e.y0} y2={e.y} class="kilavuz" />
            {/if}
            <text x={cizimG + 7 * olcek} y={e.y} dy="0.35em">
              <tspan class="ad">{partiKisa(e.id)}</tspan>
              <tspan class="deger" dx={4 * olcek}>{ceviri.sayi(e.son, 1)}</tspan>
            </text>
          </g>
        {/each}

        {#if imlec !== null}
          <line x1={x(imlec)} x2={x(imlec)} y1={UST} y2={Y} class="imlec" />
          {#each seriler as s (s.id)}
            <circle
              cx={x(imlec)}
              cy={y(s.o[imlec])}
              r={3.5 * olcek}
              fill={partiHaritasi[s.id]?.renk}
              class="imlec-nokta"
              class:sonuk={odak !== null && odak !== s.id}
            />
          {/each}
        {/if}
      </svg>

      {#if imlec !== null}
        <div
          class="ipucu"
          class:solda={ipucuSolda}
          style:--x="{(x(imlec) / G) * 100}%"
          aria-hidden="true"
        >
          <b>{gunTarihi(imlec)}</b>
          <ul>
            {#each imlecDegerleri as d (d.id)}
              <li class:sonuk={odak !== null && odak !== d.id}>
                <i style:background={partiHaritasi[d.id]?.renk}></i>
                <span>{partiKisa(d.id)}</span>
                <span class="sayi">{yp(d.v)}</span>
              </li>
            {/each}
          </ul>
        </div>
      {/if}
    </div>
    <p class="not">{t('anket.not')}</p>
  </section>
{/if}

<style>
  .egilim {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 6px;
  }

  .lejant {
    display: flex;
    flex-wrap: wrap;
    gap: 4px 6px;
    margin-top: 6px;
  }

  .lejant button {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    min-height: 32px;
    padding: 0 10px;
    border: 1px solid var(--cizgi);
    border-radius: 999px;
    background: var(--yuzey);
    color: var(--murekkep);
    font: inherit;
    font-size: var(--t-13);
    font-weight: 600;
    cursor: pointer;
    transition:
      opacity 160ms var(--ease),
      border-color 160ms var(--ease);
  }

  .lejant button:hover {
    border-color: var(--cizgi-guclu);
  }

  .lejant button[aria-pressed='true'] {
    border-color: var(--murekkep);
  }

  .lejant button.sonuk {
    opacity: 0.55;
  }

  .lejant i,
  .ipucu i {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 3px;
    flex: none;
  }

  .cerceve {
    position: relative;
    margin-top: 4px;
  }

  svg {
    display: block;
    width: 100%;
    height: auto;
    touch-action: pan-y;
    user-select: none;
  }

  .izgara {
    stroke: var(--cizgi);
  }

  .izgara.taban {
    stroke: var(--cizgi-guclu);
  }

  .baraj {
    stroke: var(--ikincil);
    stroke-dasharray: 4 4;
    opacity: 0.8;
  }

  .eksen {
    font-size: calc(12px * var(--olcek, 1));
    fill: var(--ikincil);
  }

  .baraj-etiket {
    font-weight: 600;
    paint-order: stroke;
    stroke: var(--zemin);
    stroke-width: calc(4px * var(--olcek, 1));
    stroke-linejoin: round;
  }

  .cizgi {
    fill: none;
    stroke-width: 2;
    stroke-linejoin: round;
    stroke-linecap: round;
    vector-effect: non-scaling-stroke;
    transition: opacity 160ms var(--ease);
  }

  .cizgi.odak {
    stroke-width: 2.5;
  }

  .cizgi.sonuk,
  .imlec-nokta.sonuk {
    opacity: 0.18;
  }

  .bant {
    opacity: 0.16;
  }

  .nokta {
    opacity: 0.55;
    stroke: var(--zemin);
    stroke-width: 1;
    vector-effect: non-scaling-stroke;
  }

  .etiket text {
    font-size: calc(12px * var(--olcek, 1));
    fill: var(--murekkep);
  }

  .etiket .ad {
    font-weight: 600;
  }

  .etiket .deger {
    fill: var(--ikincil);
    font-variant-numeric: tabular-nums;
  }

  .etiket.sonuk {
    opacity: 0.35;
  }

  .kilavuz {
    stroke: var(--cizgi-guclu);
    vector-effect: non-scaling-stroke;
  }

  .imlec {
    stroke: var(--murekkep);
    stroke-width: 1;
    opacity: 0.5;
    vector-effect: non-scaling-stroke;
  }

  .imlec-nokta {
    stroke: var(--zemin);
    stroke-width: 2;
    vector-effect: non-scaling-stroke;
  }

  .ipucu {
    position: absolute;
    top: 0;
    left: calc(var(--x) + 12px);
    min-width: 132px;
    padding: 8px 10px;
    border: 1px solid var(--cizgi);
    border-radius: 8px;
    background: var(--yuzey);
    box-shadow: 0 6px 18px rgb(0 0 0 / 0.12);
    font-size: var(--t-12);
    pointer-events: none;
    z-index: 2;
  }

  .ipucu.solda {
    left: auto;
    right: calc(100% - var(--x) + 12px);
  }

  .ipucu b {
    display: block;
    margin-bottom: 4px;
    font-weight: 700;
  }

  .ipucu ul {
    list-style: none;
    display: grid;
    gap: 1px;
  }

  .ipucu li {
    display: grid;
    grid-template-columns: 10px 1fr auto;
    align-items: center;
    gap: 6px;
  }

  .ipucu li.sonuk {
    opacity: 0.45;
  }

  .ipucu .sayi {
    font-variant-numeric: tabular-nums;
    font-weight: 600;
  }

  .not {
    font-size: var(--t-12);
    color: var(--ikincil);
  }
</style>
