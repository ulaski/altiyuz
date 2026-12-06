<script lang="ts">
  /**
   * Anket ortalamasının günlük seyri (yapısal kırılmadan bugüne), iki panelde: üstte büyük partiler (en az bir
   * gün %15'i geçen), altta öbürleri ve %7 baraj çizgisi. İki panelde bir puan aynı yüksekliktir, eğimler
   * karşılaştırılabilir. Sağdaki parti adına dokununca o partinin %90 belirsizlik bandı (±1,645 standart sapma) ve ham anketleri
   * görünür. İmleçle o günün değerleri okunur.
   */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { partiKisa } from '../../lib/gorunum'

  const a = $derived(durum.anketler)

  const G = 600
  /** Büyük parti eşiği (puan) */
  const BUYUK = 15
  /** Bir puanın yüksekliği (SVG birimi), iki panelde aynı */
  const BIRIM = 24
  let genislik = $state(G)
  /** SVG ölçeklense de yazılar ekranda sabit boyutta kalsın */
  const olcek = $derived(G / Math.max(200, genislik))
  const UST = $derived(10 * olcek)
  const SAG = $derived(104 * olcek)
  const SOL = $derived(22 * olcek)
  const ARA = $derived(26 * olcek)
  const EKSEN = $derived(8 + 14 * olcek)
  const GUN = 86_400_000

  let odak = $state<string | null>(null)
  let imlec = $state<number | null>(null)

  const bas = $derived(a ? Date.parse(a.seri.baslangic) : 0)
  const seriler = $derived(
    a
      ? Object.entries(a.seri.partiler)
          .map(([id, v]) => ({ id, o: v.o, s: v.s, son: v.o[v.o.length - 1], enCok: Math.max(...v.o) }))
          .sort((x, y) => y.son - x.son)
      : [],
  )
  const N = $derived(seriler[0]?.o.length ?? 0)
  const cizimG = $derived(G - SAG)
  const cizimW = $derived(cizimG - SOL)
  const x = (i: number) => SOL + (N > 1 ? (i / (N - 1)) * cizimW : 0)

  interface Panel {
    seriler: typeof seriler
    alt: number
    ust: number
    /** Panelin üst kenarı ve yüksekliği (SVG birimi) */
    y0: number
    h: number
    izgara: number[]
    baraj: boolean
  }

  /** Paneller: büyükler (varsa) üstte dar bir aralıkta, öbürleri altta 0'dan; bir puan iki panelde eşit boy */
  const paneller = $derived.by((): Panel[] => {
    const buyuk = seriler.filter((q) => q.enCok >= BUYUK)
    const kucuk = seriler.filter((q) => q.enCok < BUYUK)
    const altUst = Math.max(10, Math.ceil((Math.max(0, ...kucuk.map((q) => q.enCok)) + 0.5) / 5) * 5)
    const birim = BIRIM
    const out: Panel[] = []
    let y0 = UST
    if (buyuk.length && kucuk.length) {
      const degerler = buyuk.flatMap((q) => q.o)
      const lo = Math.floor(Math.min(...degerler) - 1)
      const hi = Math.ceil(Math.max(...degerler) + 1)
      const h = (hi - lo) * birim
      const izgara: number[] = []
      for (let v = Math.ceil(lo / 5) * 5; v <= hi; v += 5) izgara.push(v)
      out.push({ seriler: buyuk, alt: lo, ust: hi, y0, h, izgara, baraj: false })
      y0 += h + ARA
    }
    const liste = out.length ? kucuk : seriler
    const ust = out.length ? altUst : Math.max(10, Math.ceil((Math.max(0, ...seriler.map((q) => q.enCok)) + 2) / 5) * 5)
    const h = out.length ? altUst * birim : Math.min(ust * birim, 400)
    const izgara: number[] = []
    for (let v = 0; v <= ust; v += ust > 20 ? 10 : 5) izgara.push(v)
    out.push({ seriler: liste, alt: 0, ust, y0, h, izgara, baraj: true })
    return out
  })
  const Y = $derived(paneller.length ? paneller[paneller.length - 1].y0 + paneller[paneller.length - 1].h : 300)
  const panelOf = $derived(new Map(paneller.flatMap((p) => p.seriler.map((q) => [q.id, p] as const))))
  const y = (p: Panel, v: number) => p.y0 + (1 - (Math.max(p.alt, Math.min(p.ust, v)) - p.alt) / (p.ust - p.alt)) * p.h

  const cizgi = (p: Panel, o: number[]) =>
    o.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(p, v).toFixed(1)}`).join('')
  /** %90 aralık: sayfadaki bütün aralıklarla aynı genişlik */
  const Z90 = 1.645
  const bant = (p: Panel, o: number[], s: number[]) => {
    const ust = o.map((v, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(p, v + Z90 * s[i]).toFixed(1)}`).join('')
    const alt = o
      .map((v, i) => [i, v] as const)
      .reverse()
      .map(([i, v]) => `L${x(i).toFixed(1)},${y(p, Math.max(0, v - Z90 * s[i])).toFixed(1)}`)
      .join('')
    return ust + alt + 'Z'
  }

  /** Sağ uç etiketleri: her panelde çizginin bittiği yükseklikte, üst üste binmeyecek kadar aralıklı */
  const etiketler = $derived.by(() => {
    const ara = 14 * olcek
    return paneller.flatMap((p) => {
      const e = p.seriler
        .map((q) => ({ id: q.id, son: q.son, y0: y(p, q.son), y: y(p, q.son) }))
        .sort((m, n) => m.y0 - n.y0)
      for (let k = 1; k < e.length; k++) e[k].y = Math.max(e[k].y, e[k - 1].y + ara)
      const enAlt = p.y0 + p.h - 2
      if (e.length && e[e.length - 1].y > enAlt) {
        e[e.length - 1].y = enAlt
        for (let k = e.length - 2; k >= 0; k--) e[k].y = Math.min(e[k].y, e[k + 1].y - ara)
      }
      return e
    })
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
    // Sağdaki etiket sütununda imleç yok: etiketler dokunulabilir
    if (vx > cizimG + 2) {
      imlec = null
      return
    }
    imlec = Math.max(0, Math.min(N - 1, Math.round(((vx - SOL) / cizimW) * (N - 1))))
  }

  const sec = (id: string) => (odak = odak === id ? null : id)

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

    <div class="cerceve">
      <svg
        bind:clientWidth={genislik}
        style:--olcek={olcek}
        viewBox="0 0 {G} {Y + EKSEN}"
        role="group"
        aria-label={t('anket.ozet', { tarih: ceviri.tarih(a.tarih), degerler: aciklama })}
        onpointermove={imlecGuncelle}
        onpointerdown={imlecGuncelle}
        onpointerleave={() => (imlec = null)}
      >
        {#each paneller as p, pi (pi)}
          {#each p.izgara as v (v)}
            <line x1={SOL} x2={cizimG} y1={y(p, v)} y2={y(p, v)} class:taban={v === 0} class="izgara" />
            <text x={SOL - 5 * olcek} y={y(p, v)} dy="0.35em" text-anchor="end" class="eksen">{v}</text>
          {/each}
          {#if p.baraj}
            <line x1={SOL} x2={cizimG} y1={y(p, 7)} y2={y(p, 7)} class="baraj" />
            <!-- Baraj eksende "7" olarak; çizgiler 7 civarında yoğun olduğundan grafiğin içine yazı konmaz -->
            <text x={SOL - 5 * olcek} y={y(p, 7)} dy="0.35em" text-anchor="end" class="eksen baraj-etiket">7</text>
          {/if}
          {#if p.alt > 0}
            <!-- Eksen 0'dan başlamıyor: panelin alt kenarında kırık işareti -->
            <path
              d="M{SOL - 4 * olcek},{p.y0 + p.h + 2 * olcek} l{8 * olcek},{-4 * olcek} M{SOL - 4 * olcek},{p.y0 + p.h + 6 * olcek} l{8 * olcek},{-4 * olcek}"
              class="kirik"
            />
          {/if}
        {/each}

        {#each aylar as m (m.i)}
          <line x1={x(m.i)} x2={x(m.i)} y1={Y} y2={Y + 4 * olcek} class="izgara" />
          <text x={x(m.i)} y={Y + 4 + 12 * olcek} text-anchor="middle" class="eksen">{m.ad}</text>
        {/each}

        {#if odak}
          {@const s = seriler.find((q) => q.id === odak)}
          {@const p = s ? panelOf.get(s.id) : undefined}
          {#if s && p}
            <path d={bant(p, s.o, s.s)} fill={partiHaritasi[s.id]?.renk} class="bant" />
            {#each noktalar as q, k (k)}
              {@const r = 3 * olcek}
              {#if q.v > p.ust}
                <!-- Panelin üstünde kalan anket: üst kenarda yukarı ok -->
                <path
                  d="M{x(q.i)},{p.y0 - r} l{r},{1.6 * r} h{-2 * r}Z"
                  fill={partiHaritasi[odak]?.renk}
                  class="nokta"
                />
              {:else if q.v < p.alt}
                <path
                  d="M{x(q.i)},{p.y0 + p.h + r} l{r},{-1.6 * r} h{-2 * r}Z"
                  fill={partiHaritasi[odak]?.renk}
                  class="nokta"
                />
              {:else}
                <circle cx={x(q.i)} cy={y(p, q.v)} {r} fill={partiHaritasi[odak]?.renk} class="nokta" />
              {/if}
            {/each}
          {/if}
        {/if}

        {#each [...seriler].reverse() as s (s.id)}
          {@const p = panelOf.get(s.id)}
          {#if p}
            <path
              d={cizgi(p, s.o)}
              stroke={partiHaritasi[s.id]?.renk}
              class="cizgi"
              class:sonuk={odak !== null && odak !== s.id}
              class:odak={odak === s.id}
            />
          {/if}
        {/each}

        {#each etiketler as e (e.id)}
          <!-- svelte-ignore a11y_no_noninteractive_tabindex -->
          <g
            class="etiket"
            class:sonuk={odak !== null && odak !== e.id}
            class:secili={odak === e.id}
            role="button"
            tabindex="0"
            aria-pressed={odak === e.id}
            aria-label={`${partiKisa(e.id)} ${yp(e.son)}`}
            onclick={() => sec(e.id)}
            onkeydown={(ev) => {
              if (ev.key === 'Enter' || ev.key === ' ') {
                ev.preventDefault()
                sec(e.id)
              }
            }}
          >
            <rect x={cizimG + 3 * olcek} y={e.y - 8 * olcek} width={SAG - 3 * olcek} height={16 * olcek} class="hedef" />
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
          {#each paneller as p, pi (pi)}
            <line x1={x(imlec)} x2={x(imlec)} y1={p.y0} y2={p.y0 + p.h} class="imlec" />
          {/each}
          {#each seriler as s (s.id)}
            {@const p = panelOf.get(s.id)}
            {#if p}
              <circle
                cx={x(imlec)}
                cy={y(p, s.o[imlec])}
                r={3.5 * olcek}
                fill={partiHaritasi[s.id]?.renk}
                class="imlec-nokta"
                class:sonuk={odak !== null && odak !== s.id}
              />
            {/if}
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
    <!-- Grafikteki ad etiketleri sık dizilir; parmakla seçmek için ayrı düğmeler -->
    <div class="lejant" role="group" aria-label={t('anket.partiSec')}>
      {#each seriler as e (e.id)}
        <button aria-pressed={odak === e.id} onclick={() => sec(e.id)}>
          <i style:background={partiHaritasi[e.id]?.renk}></i>{partiKisa(e.id)}
        </button>
      {/each}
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
    font-weight: 700;
    fill: var(--murekkep);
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

  .etiket {
    cursor: pointer;
    outline: none;
  }

  .etiket .hedef {
    fill: transparent;
  }

  .etiket:hover .ad,
  .etiket:focus-visible .ad {
    text-decoration: underline;
  }

  .etiket:focus-visible .hedef {
    fill: var(--cizgi);
  }

  .etiket.secili .ad {
    font-weight: 800;
  }

  .etiket.sonuk {
    opacity: 0.35;
  }

  .kirik {
    stroke: var(--ikincil);
    fill: none;
    vector-effect: non-scaling-stroke;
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
  .lejant {
    display: flex;
    flex-wrap: wrap;
    gap: 4px 6px;
    margin-top: 10px;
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

  @media (pointer: coarse) {
    .lejant button {
      min-height: 44px;
    }
  }

  .lejant button[aria-pressed='true'] {
    border-color: var(--cizgi-guclu);
    background: var(--yuzey-2);
    color: var(--murekkep);
  }

  .lejant i {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex: none;
  }
</style>
