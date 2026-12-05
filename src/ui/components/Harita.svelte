<script lang="ts">
  /**
   * 87 seçim bölgeli Türkiye haritası (d3-geo + TopoJSON, SVG), yakınlaştırılabilir.
   *
   * Yakınlaştırma (d3-zoom) sayfa kaydırmasını engellememek için "işbirlikçi" çalışır:
   * - Fare tekerleği yalnızca Ctrl/⌘ ile yakınlaştırır (dokunmatik yüzey kıstırması da bu yoldan gelir).
   * - Dokunmatikte iki parmakla yakınlaştırılır; yakınken tek parmakla kaydırılır.
   * - Düğmeler (+ / − / sıfırla), çift tıklama ve listeden bölge seçimi de yakınlaştırır.
   * İstanbul'un üç bölgesi küçük kaldığı için yakın değilken Karadeniz üzerinde büyütülmüş ek harita görünür.
   */
  import { geoMercator, geoPath, type GeoPath } from 'd3-geo'
  import { select } from 'd3-selection'
  import 'd3-transition'
  import { zoom, zoomIdentity, type D3ZoomEvent, type ZoomBehavior, type ZoomTransform } from 'd3-zoom'
  import type { Feature, FeatureCollection, Geometry } from 'geojson'
  import { onMount } from 'svelte'
  import { feature } from 'topojson-client'
  import type { GeometryCollection, Topology } from 'topojson-specification'
  import { t } from '../../lib/i18n.svelte'

  let {
    topo,
    bolgeIdleri,
    bolgeAdlari = [],
    renkler,
    secili = null,
    onsec,
  }: {
    topo: unknown
    /** bolgeler.json sırasıyla bölge kimlikleri */
    bolgeIdleri: string[]
    /** bolgeIdleri sırasıyla görünen adlar (yakınlaşınca etiket olarak) */
    bolgeAdlari?: string[]
    /** bolgeIdleri sırasıyla dolgu renkleri */
    renkler: string[]
    secili?: number | null
    onsec?: (i: number | null) => void
  } = $props()

  const G = 1000
  const Y = 500
  const UST = 64
  const K_MAKS = 10

  let svg: SVGSVGElement
  let donusum = $state<ZoomTransform>(zoomIdentity)
  let ipucu = $state('')
  let ipucuZaman: ReturnType<typeof setTimeout> | undefined
  let davranis: ZoomBehavior<SVGSVGElement, unknown> | null = null

  const yakin = $derived(donusum.k > 1.02)

  const cizim = $derived.by(() => {
    const tp = topo as Topology<{ bolgeler: GeometryCollection }>
    const fc = feature(tp, tp.objects.bolgeler) as unknown as FeatureCollection<Geometry>
    const indeks = new Map(bolgeIdleri.map((id, i) => [id, i]))
    const proj = geoMercator().fitExtent(
      [
        [8, UST],
        [G - 8, Y - 8],
      ],
      fc,
    )
    const yol: GeoPath = geoPath(proj)
    const ozellik = new Map<number, Feature<Geometry>>()
    const ana = fc.features.map((f: Feature<Geometry>) => {
      const i = indeks.get(String(f.id)) ?? -1
      ozellik.set(i, f)
      const [[bx0], [bx1]] = yol.bounds(f)
      const [cx, cy] = yol.centroid(f)
      return { i, d: yol(f) ?? '', cx, cy, genislik: bx1 - bx0 }
    })

    // İstanbul eki
    const ist = fc.features.filter((f) => String(f.id).startsWith('istanbul'))
    const istFc = { type: 'FeatureCollection', features: ist } as FeatureCollection<Geometry>
    const ek = { x: 250, y: 4, g: 200, y2: 116 }
    const yi = geoPath(
      geoMercator().fitExtent(
        [
          [ek.x + 10, ek.y + 22],
          [ek.x + ek.g - 10, ek.y + ek.y2 - 8],
        ],
        istFc,
      ),
    )
    const istanbul = ist.map((f) => ({ i: indeks.get(String(f.id)) ?? -1, d: yi(f) ?? '' }))
    const [[, y0], [x1]] = yol.bounds(istFc)
    return { ana, istanbul, ek, istKutu: { y0, x1 }, yol, ozellik }
  })

  const azHareket = () => matchMedia('(prefers-reduced-motion: reduce)').matches

  function ipucuGoster(metin: string) {
    ipucu = metin
    clearTimeout(ipucuZaman)
    ipucuZaman = setTimeout(() => (ipucu = ''), 1600)
  }

  onMount(() => {
    davranis = zoom<SVGSVGElement, unknown>()
      .scaleExtent([1, K_MAKS])
      .translateExtent([
        [0, 0],
        [G, Y],
      ])
      .filter((e: Event) => {
        if (e.type === 'wheel') {
          const w = e as WheelEvent
          if (w.ctrlKey || w.metaKey) return true
          ipucuGoster(t('harita.ipucuTeker'))
          return false
        }
        if (e.type === 'touchstart') return (e as TouchEvent).touches.length > 1 || donusum.k > 1.02
        if (e.type === 'mousedown') return (e as MouseEvent).button === 0 && donusum.k > 1.02
        return !(e as MouseEvent).button
      })
      .on('zoom', (e: D3ZoomEvent<SVGSVGElement, unknown>) => {
        donusum = e.transform
      })
    select(svg).call(davranis)
    return () => {
      select(svg).on('.zoom', null)
      clearTimeout(ipucuZaman)
    }
  })

  // Yakın değilken sayfa dikey kaydırılabilsin; yakınken tüm hareket haritaya
  $effect(() => {
    if (svg) svg.style.touchAction = yakin ? 'none' : 'pan-y'
  })

  function uygula(hedef: ZoomTransform) {
    if (!davranis) return
    select(svg)
      .transition()
      .duration(azHareket() ? 0 : 450)
      .call(davranis.transform, hedef)
  }

  function olcekle(carpan: number) {
    if (!davranis) return
    select(svg)
      .transition()
      .duration(azHareket() ? 0 : 250)
      .call(davranis.scaleBy, carpan)
  }

  export function sifirla() {
    uygula(zoomIdentity)
  }

  /** Bölgeye yakınlaştır (listeden seçimde kullanılır). */
  export function odakla(i: number) {
    const f = cizim.ozellik.get(i)
    if (!f) return
    const [[x0, y0], [x1, y1]] = cizim.yol.bounds(f)
    const k = Math.max(1, Math.min(K_MAKS, 0.55 / Math.max((x1 - x0) / G, (y1 - y0) / Y)))
    const cx = (x0 + x1) / 2
    const cy = (y0 + y1) / 2
    uygula(zoomIdentity.translate(G / 2, Y / 2).scale(k).translate(-cx, -cy))
  }

  function tikla(i: number) {
    onsec?.(secili === i ? null : i)
  }
</script>

<div class="harita" class:yakin>
  <svg bind:this={svg} class="cizim" viewBox="0 0 {G} {Y}" aria-hidden="true">
    <g transform={donusum.toString()}>
      {#each cizim.ana as b (b.i)}
        <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions (klavye için bölge seçici var) -->
        <path
          d={b.d}
          fill={renkler[b.i]}
          class:soluk={secili !== null && secili !== b.i}
          onclick={() => tikla(b.i)}
        />
      {/each}
      {#if secili !== null}
        {#each cizim.ana.filter((b) => b.i === secili) as b (b.i)}
          <path d={b.d} class="vurgu" />
        {/each}
      {/if}
      {#if donusum.k >= 2}
        {#each cizim.ana.filter((b) => b.genislik * donusum.k > 70 && bolgeAdlari[b.i]) as b (b.i)}
          <text x={b.cx} y={b.cy} font-size={13 / donusum.k} class="etiket">{bolgeAdlari[b.i]}</text>
        {/each}
      {/if}
    </g>
    <g class="ek" class:gizli={yakin}>
      <line x1={cizim.istKutu.x1} y1={cizim.istKutu.y0} x2={cizim.ek.x} y2={cizim.ek.y + cizim.ek.y2} class="bag" />
      <rect x={cizim.ek.x} y={cizim.ek.y} width={cizim.ek.g} height={cizim.ek.y2} rx="8" />
      <text x={cizim.ek.x + 10} y={cizim.ek.y + 16}>İstanbul</text>
      {#each cizim.istanbul as b (b.i)}
        <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions (klavye için bölge seçici var) -->
        <path
          d={b.d}
          fill={renkler[b.i]}
          class:soluk={secili !== null && secili !== b.i}
          onclick={() => tikla(b.i)}
        />
        {#if secili === b.i}
          <path d={b.d} class="vurgu" />
        {/if}
      {/each}
    </g>
  </svg>

  <div class="kontroller">
    <button onclick={() => olcekle(1.8)} aria-label={t('harita.yakinlas')} disabled={donusum.k >= K_MAKS - 0.01}>
      <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"
        ><path d="M10 4v12M4 10h12" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" /></svg
      >
    </button>
    <button onclick={() => olcekle(1 / 1.8)} aria-label={t('harita.uzaklas')} disabled={!yakin}>
      <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"
        ><path d="M4 10h12" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" /></svg
      >
    </button>
    {#if yakin}
      <button onclick={sifirla} aria-label={t('harita.sifirla')}>
        <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"
          ><path
            d="M4 8V4h4M16 12v4h-4M4 4l5 5M16 16l-5-5"
            fill="none"
            stroke="currentColor"
            stroke-width="1.6"
            stroke-linecap="round"
            stroke-linejoin="round"
          /></svg
        >
      </button>
    {/if}
  </div>

  {#if ipucu}
    <p class="ipucu" role="status">{ipucu}</p>
  {/if}
</div>

<style>
  .harita {
    position: relative;
    border-radius: var(--r-m);
    overflow: hidden;
  }

  .cizim {
    display: block;
    width: 100%;
    height: auto;
    user-select: none;
    -webkit-tap-highlight-color: transparent;
  }

  .yakin .cizim {
    cursor: grab;
  }

  .yakin .cizim:active {
    cursor: grabbing;
  }

  .cizim path {
    stroke: var(--zemin);
    stroke-width: 0.9;
    stroke-linejoin: round;
    vector-effect: non-scaling-stroke;
    cursor: pointer;
    transition:
      fill 300ms var(--ease),
      opacity 200ms var(--ease);
  }

  .cizim path:hover {
    opacity: 0.82;
  }

  .cizim path.soluk {
    opacity: 0.55;
  }

  .cizim path.vurgu {
    fill: none;
    stroke: var(--murekkep);
    stroke-width: 2.2;
    pointer-events: none;
  }

  .etiket {
    fill: var(--murekkep);
    font-weight: 650;
    text-anchor: middle;
    dominant-baseline: middle;
    paint-order: stroke;
    stroke: rgb(255 255 255 / 0.85);
    stroke-width: 3px;
    vector-effect: non-scaling-stroke;
    pointer-events: none;
  }

  .ek {
    transition: opacity 200ms var(--ease);
  }

  .ek.gizli {
    opacity: 0;
    pointer-events: none;
  }

  .ek rect {
    fill: var(--yuzey);
    stroke: var(--cizgi-guclu);
    stroke-width: 1;
  }

  .ek text {
    font-size: 13px;
    font-weight: 700;
    fill: var(--ikincil);
  }

  .bag {
    stroke: var(--cizgi-guclu);
    stroke-width: 1;
    stroke-dasharray: 3 3;
  }

  .kontroller {
    position: absolute;
    right: 6px;
    top: 6px;
    display: flex;
    gap: 1px;
    border-radius: var(--r-m);
    overflow: hidden;
    border: 1px solid var(--cizgi-guclu);
    background: var(--cizgi-guclu);
    box-shadow:
      0 1px 2px rgb(22 24 29 / 0.06),
      0 2px 8px rgb(22 24 29 / 0.06);
  }

  .kontroller button {
    width: 44px;
    height: 44px;
    display: grid;
    place-items: center;
    border: 0;
    background: var(--yuzey);
    color: var(--murekkep);
  }

  .kontroller button:hover:not(:disabled) {
    background: var(--yuzey-2);
  }

  .kontroller button:disabled {
    color: var(--soluk);
    cursor: default;
  }

  .ipucu {
    position: absolute;
    inset: 0;
    display: grid;
    place-items: center;
    margin: 0;
    background: rgb(22 24 29 / 0.45);
    color: #fff;
    font-size: var(--t-15);
    font-weight: 650;
    text-align: center;
    padding: 16px;
    pointer-events: none;
    animation: belir 160ms var(--ease);
  }

  @keyframes belir {
    from {
      opacity: 0;
    }
  }
</style>
