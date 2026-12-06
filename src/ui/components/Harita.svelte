<script lang="ts">
  /**
   * 87 seçim bölgeli Türkiye haritası (d3-geo + TopoJSON, SVG), yakınlaştırılabilir.
   *
   * Yakınlaştırma (d3-zoom) sayfa kaydırmasını engellememek için "işbirlikçi" çalışır:
   * - Fare tekerleği yalnızca Ctrl/⌘ ile yakınlaştırır (dokunmatik yüzey kıstırması da bu yoldan gelir).
   * - Dokunmatikte harita iki parmakla yakınlaştırılır ve kaydırılır; tek parmak her zaman sayfayı kaydırır (yakınken
   *   de: bölge seçilince gelen otomatik yakınlaşma sayfayı kilitlemesin). Tek parmakla haritada gezinmeye çalışana bir
   *   kez ipucu gösterilir.
   * - Düğmeler (+ / − / sıfırla) ve çift tıklama da yakınlaştırır.
   *
   * Bölge seçilince (haritadan ya da aramadan) harita bölgeye hafifçe yakınlaşır ve `kart`
   * içeriği bölgenin yanında açılır (dar ekranda haritanın altında). Dışarı tıklayınca ya da
   * Esc'ye basınca kart kapanır, harita seçimden önceki haline döner. Kapatma tıklamayla (click) olur, dokunup
   * sayfayı kaydırmak seçimi kapatmaz.
   */
  import { geoMercator, geoPath, type GeoPath } from 'd3-geo'
  import { select } from 'd3-selection'
  import 'd3-transition'
  import { zoom, zoomIdentity, type D3ZoomEvent, type ZoomBehavior, type ZoomTransform } from 'd3-zoom'
  import type { Feature, FeatureCollection, Geometry } from 'geojson'
  import { onMount, untrack, type Snippet } from 'svelte'
  import { fade, fly, scale } from 'svelte/transition'
  import { cubicOut } from 'svelte/easing'
  import { feature } from 'topojson-client'
  import type { GeometryCollection, Topology } from 'topojson-specification'
  import { t } from '../../lib/i18n.svelte'

  let {
    topo,
    bolgeIdleri,
    bolgeAdlari = [],
    renkler,
    secili = null,
    isaretli = null,
    yuzenKart = false,
    onsec,
    kart,
  }: {
    topo: unknown
    /** bolgeler.json sırasıyla bölge kimlikleri */
    bolgeIdleri: string[]
    /** bolgeIdleri sırasıyla görünen adlar (yakınlaşınca etiket olarak) */
    bolgeAdlari?: string[]
    /** bolgeIdleri sırasıyla dolgu renkleri */
    renkler: string[]
    secili?: number | null
    /** Geçici vurgu (ör. meclis grafiğinde üstüne gelinen sandalyenin bölgesi) */
    isaretli?: number | null
    /** Dar olsa da kartı haritanın üstünde göster (yüksekliği sabit yerleşimde alta kart sığmaz) */
    yuzenKart?: boolean
    onsec?: (i: number | null) => void
    /** Seçili bölge için açılan mini kartın içeriği */
    kart?: Snippet<[number]>
  } = $props()

  const G = 1000
  const K_MAKS = 10
  const SERIT = 100
  const DAR = 600

  let kap: HTMLDivElement
  let svg: SVGSVGElement
  let genislik = $state(G)
  let donusum = $state<ZoomTransform>(zoomIdentity)
  let ipucu = $state('')
  let ipucuZaman: ReturnType<typeof setTimeout> | undefined
  let davranis: ZoomBehavior<SVGSVGElement, unknown> | null = null
  /** Seçimden önceki görünüm; seçim kalkınca buna dönülür */
  let onceki: ZoomTransform | null = null

  const yakin = $derived(donusum.k > 1.02)
  const dar = $derived(genislik < DAR)
  /**
   * Dar ekranda haritanın üstüne İstanbul eki için deniz şeridi eklenir: harita aynı ölçekte, SERIT kadar aşağıda.
   * Geniş ekranda ek, Karadeniz'deki boşluğa sığar.
   */
  const serit = $derived(dar ? SERIT : 0)
  const Y = $derived(500 + serit)
  const UST = $derived(64 + serit)
  /** Ekrandaki 1 piksel kaç SVG birimi: metinler ekranda sabit boyutta kalsın */
  const olcek = $derived(G / Math.max(1, genislik))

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
    return { ana, yol, ozellik, fc, indeks }
  })

  /**
   * İstanbul eki: İstanbul'un hemen üstünde, Karadeniz'de; kutu İstanbul'un en-boy oranına yakın. Geniş ekranda
   * x 146–332 aralığında kıyı y ≥ 105, kutu 100'de biter. Dar ekranda kıyı SERIT kadar aşağıda (x 146–566 aralığında
   * y ≥ 170), kutu 164'te biter ve İstanbul yaklaşık iki kat büyük çizilir.
   */
  const ekCizim = $derived.by(() => {
    const ist = cizim.fc.features.filter((f) => String(f.id).startsWith('istanbul'))
    const istFc = { type: 'FeatureCollection', features: ist } as FeatureCollection<Geometry>
    const ek = dar ? { x: 146, y: 6, g: 420, y2: 158 } : { x: 146, y: 4, g: 186, y2: 96 }
    const yi = geoPath(
      geoMercator().fitExtent(
        [
          [ek.x + 8, ek.y + 8],
          [ek.x + ek.g - 8, ek.y + ek.y2 - 8],
        ],
        istFc,
      ),
    )
    const yollar = ist.map((f) => ({ i: cizim.indeks.get(String(f.id)) ?? -1, d: yi(f) ?? '' }))
    return { ek, yollar }
  })

  const azHareket = () => matchMedia('(prefers-reduced-motion: reduce)').matches
  const sure = (ms: number) => (azHareket() ? 0 : ms)

  function ipucuGoster(tur: 'teker' | 'dokunma' = 'teker') {
    try {
      if (sessionStorage.getItem(`altiyuz-${tur}-ipucu`)) return
      sessionStorage.setItem(`altiyuz-${tur}-ipucu`, '1')
    } catch {
      /* depolama kapalı */
    }
    const mac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent)
    ipucu = tur === 'dokunma' ? t('harita.ipucuDokunma') : t('harita.ipucuTeker', { tus: mac ? '⌘' : 'Ctrl' })
    clearTimeout(ipucuZaman)
    ipucuZaman = setTimeout(() => (ipucu = ''), 2600)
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
          ipucuGoster()
          return false
        }
        if (e.type === 'touchstart') {
          if ((e as TouchEvent).touches.length > 1) return true
          if (donusum.k > 1.02) ipucuGoster('dokunma')
          return false
        }
        if (e.type === 'mousedown') return (e as MouseEvent).button === 0 && donusum.k > 1.02
        return !(e as MouseEvent).button
      })
      .on('zoom', (e: D3ZoomEvent<SVGSVGElement, unknown>) => {
        donusum = e.transform
      })
    select(svg).call(davranis)

    // Harita alanının dışına tıklanınca seçimi kapat
    // Olayın yolu tıklama anında saptanır: arama listesindeki öğe seçimden sonra DOM'dan kalksa da
    // (Svelte güncellemesi dinleyiciler arasında çalışır) harita alanının içinde sayılır.
    const disari = (e: MouseEvent) => {
      if (secili === null) return
      if (e.composedPath().some((n) => n instanceof Element && n.hasAttribute('data-harita-alani'))) return
      onsec?.(null)
    }
    const esc = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && secili !== null) onsec?.(null)
    }
    // Yakalama evresinde: başka bir bölge seçen düğme (kıl payı listesi gibi) yeni seçimi bundan sonra yapar
    document.addEventListener('click', disari, true)
    window.addEventListener('keydown', esc)
    return () => {
      select(svg).on('.zoom', null)
      clearTimeout(ipucuZaman)
      document.removeEventListener('click', disari, true)
      window.removeEventListener('keydown', esc)
    }
  })

  // Dar/geniş geçişinde çizim yüksekliği değişir
  $effect(() => {
    davranis?.translateExtent([
      [0, 0],
      [G, Y],
    ])
  })

  // Tek parmakla sayfa dikey kayar (yakınken de); kıstırma ve iki parmakla kaydırma haritaya kalır
  $effect(() => {
    if (svg) svg.style.touchAction = 'pan-y'
  })

  // Seçim değişince bölgeye yakınlaş; seçim kalkınca önceki görünüme dön
  $effect(() => {
    const i = secili
    untrack(() => {
      if (!davranis) return
      if (i === null) {
        if (onceki) uygula(onceki, 550)
        onceki = null
      } else {
        onceki ??= donusum
        odakla(i)
      }
    })
  })

  function uygula(hedef: ZoomTransform, ms = 450) {
    if (!davranis) return
    select(svg).transition().duration(sure(ms)).ease(cubicOut).call(davranis.transform, hedef)
  }

  function olcekle(carpan: number) {
    if (!davranis) return
    select(svg).transition().duration(sure(250)).call(davranis.scaleBy, carpan)
  }

  export function sifirla() {
    onceki = null
    uygula(zoomIdentity)
  }

  /** Bölgeye hafifçe yakınlaş: bölge ekranın yaklaşık üçte birini kaplasın, en fazla 6 kat */
  function odakla(i: number) {
    const f = cizim.ozellik.get(i)
    if (!f) return
    const [[x0, y0], [x1, y1]] = cizim.yol.bounds(f)
    const sigdir = 0.34 / Math.max((x1 - x0) / G, (y1 - y0) / Y)
    const k = Math.max(Math.min(donusum.k, 6), Math.min(6, Math.max(1.6, sigdir)))
    const cx = (x0 + x1) / 2
    // Geniş ekranda kart için yer açmak üzere bölgeyi biraz aşağıda tut
    const cy = (y0 + y1) / 2 - (dar ? 0 : Y * 0.06) / k
    uygula(zoomIdentity.translate(G / 2, Y / 2).scale(k).translate(-cx, -cy), 650)
  }

  function tikla(i: number) {
    onsec?.(secili === i ? null : i)
  }

  /** Yüzen kartın ölçülen yüksekliği (yerleşim için) */
  let kartY = $state(0)

  /**
   * Seçili bölgenin ekrandaki konumu ve kartın yeri (piksel). Kart önce bölgenin üstüne ya da altına
   * konur; ikisine de sığmıyorsa bölgenin yanına geçer ve haritanın içinde kalacak şekilde kaydırılır.
   */
  const kartKonum = $derived.by(() => {
    if (secili === null) return null
    const b = cizim.ana.find((x) => x.i === secili)
    if (!b) return null
    const px = genislik / G
    const x = donusum.applyX(b.cx) * px
    const y = donusum.applyY(b.cy) * px
    const yukseklik = Y * px
    const kartG = Math.min(320, genislik - 24)
    const BOSLUK = 18
    const KENAR = 8
    const h = kartY
    const ustSigar = y - BOSLUK - h >= KENAR
    const altSigar = y + BOSLUK + h <= yukseklik - KENAR
    const tercihAlt = y < yukseklik * 0.42
    const yer: 'ust' | 'alt' | 'yan' =
      tercihAlt
        ? altSigar ? 'alt' : ustSigar ? 'ust' : 'yan'
        : ustSigar ? 'ust' : altSigar ? 'alt' : 'yan'
    const maxY = yukseklik - 2 * KENAR
    let sol = Math.max(12, Math.min(genislik - kartG - 12, x - kartG / 2))
    let ust: number | null = null
    let alt: number | null = null
    let koken = `${x - sol}px ${yer === 'alt' ? '0%' : '100%'}`
    if (yer === 'alt') ust = y + BOSLUK
    else if (yer === 'ust') alt = yukseklik - y + BOSLUK
    else {
      // Yanda: bölgenin sağına, sığmazsa soluna; dikeyde ortalanıp haritanın içine sıkıştırılır
      const sag = x + 24
      const soldan = x - 24 - kartG
      sol = sag + kartG <= genislik - 12 ? sag : soldan >= 12 ? soldan : sol
      ust = Math.max(KENAR, Math.min(yukseklik - Math.min(h, maxY) - KENAR, y - h / 2))
      koken = `${sol > x ? '0%' : '100%'} ${y - ust}px`
    }
    return { sol, kartG, ust, alt, koken, maxY, altta: yer === 'alt' }
  })
</script>

<div class="harita" class:yakin bind:this={kap} bind:clientWidth={genislik}>
  <div class="sahne">
    <svg bind:this={svg} class="cizim" viewBox="0 0 {G} {Y}" aria-hidden="true">
      <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions (klavye için arama kutusu var) -->
      <rect class="arka" width={G} height={Y} onclick={() => onsec?.(null)} />
      <g transform={donusum.toString()}>
        {#each cizim.ana as b (b.i)}
          <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions (klavye için arama kutusu var) -->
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
        {#if isaretli !== null && isaretli !== secili}
          {#each cizim.ana.filter((b) => b.i === isaretli) as b (b.i)}
            <path d={b.d} class="isaret" />
          {/each}
        {/if}
        {#if donusum.k >= 2}
          {#each cizim.ana.filter((b) => b.genislik * donusum.k > 80 * olcek && bolgeAdlari[b.i]) as b (b.i)}
            <text x={b.cx} y={b.cy} font-size={(12 * olcek) / donusum.k} class="etiket">{bolgeAdlari[b.i]}</text>
          {/each}
        {/if}
      </g>
      <g class="ek" class:gizli={yakin}>
        <rect x={ekCizim.ek.x} y={ekCizim.ek.y} width={ekCizim.ek.g} height={ekCizim.ek.y2} rx={4 * olcek} />
        <!-- Ad sağ üst köşede: Anadolu yakasının kuzeyi boş -->
        <text
          x={ekCizim.ek.x + ekCizim.ek.g - 6 * olcek}
          y={ekCizim.ek.y + 15 * olcek}
          font-size={12 * olcek}
          text-anchor="end">İstanbul</text
        >
        {#each ekCizim.yollar as b (b.i)}
          <!-- svelte-ignore a11y_click_events_have_key_events, a11y_no_static_element_interactions (klavye için arama kutusu var) -->
          <path
            d={b.d}
            fill={renkler[b.i]}
            class:soluk={secili !== null && secili !== b.i}
            onclick={() => tikla(b.i)}
          />
        {/each}
        {#if isaretli !== null}
          {#each ekCizim.yollar.filter((b) => b.i === isaretli) as b (b.i)}
            <path d={b.d} class="isaret" />
          {/each}
        {/if}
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
        <button onclick={() => (secili !== null ? onsec?.(null) : sifirla())} aria-label={t('harita.sifirla')}>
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
      <p class="ipucu" role="status" transition:fade={{ duration: sure(160) }}>{ipucu}</p>
    {/if}

    {#if kart && secili !== null && kartKonum && (!dar || yuzenKart)}
      {#key secili}
        <div
          class="kart yuzen"
          class:altta={kartKonum.altta}
          style:left="{kartKonum.sol}px"
          style:width="{kartKonum.kartG}px"
          style:top={kartKonum.ust === null ? 'auto' : `${kartKonum.ust}px`}
          style:bottom={kartKonum.alt === null ? 'auto' : `${kartKonum.alt}px`}
          style:max-height="{kartKonum.maxY}px"
          style:transform-origin={kartKonum.koken}
          bind:offsetHeight={kartY}
          in:scale={{ start: 0.9, duration: sure(260), easing: cubicOut, opacity: 0 }}
          out:fade={{ duration: sure(140) }}
        >
          {@render kart(secili)}
        </div>
      {/key}
    {/if}
  </div>

  {#if kart && secili !== null && dar && !yuzenKart}
    {#key secili}
      <div class="kart altkart" in:fly={{ y: 12, duration: sure(260), easing: cubicOut }} out:fade={{ duration: sure(120) }}>
        {@render kart(secili)}
      </div>
    {/key}
  {/if}
</div>

<style>
  .harita {
    position: relative;
  }

  .sahne {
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

  .arka {
    fill: transparent;
  }

  .cizim path {
    stroke: var(--zemin);
    stroke-width: 0.9;
    stroke-linejoin: round;
    vector-effect: non-scaling-stroke;
    cursor: pointer;
    transition:
      fill 300ms var(--ease),
      opacity 250ms var(--ease);
  }

  .cizim path:hover {
    opacity: 0.82;
  }

  .cizim path.soluk {
    opacity: 0.4;
  }

  .cizim path.isaret {
    fill: none;
    stroke: var(--murekkep);
    stroke-width: 2.6;
    pointer-events: none;
    animation: belir 160ms var(--ease);
  }

  @keyframes belir {
    from {
      opacity: 0;
    }
  }

  .cizim path.vurgu {
    fill: none;
    stroke: var(--murekkep);
    stroke-width: 2.4;
    pointer-events: none;
    animation: ciz 420ms var(--ease);
  }

  @keyframes ciz {
    from {
      stroke-width: 8;
      opacity: 0;
    }
  }

  .etiket {
    fill: var(--murekkep);
    font-weight: 650;
    text-anchor: middle;
    dominant-baseline: middle;
    paint-order: stroke;
    stroke: var(--zemin);
    stroke-width: 3px;
    stroke-opacity: 0.85;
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
    vector-effect: non-scaling-stroke;
  }

  .ek text {
    font-weight: 700;
    fill: var(--ikincil);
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
    box-shadow: var(--golge);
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
    left: 8px;
    bottom: 8px;
    margin: 0;
    max-width: calc(100% - 16px);
    padding: 8px 12px;
    border-radius: var(--r-m);
    background: var(--murekkep);
    color: var(--zemin);
    font-size: var(--t-13);
    font-weight: 600;
    pointer-events: none;
    box-shadow: var(--golge);
  }

  .kart {
    background: var(--yuzey);
    border: 1px solid var(--cizgi-guclu);
    border-radius: var(--r-l);
    box-shadow: var(--golge);
    padding: 14px;
  }

  .yuzen {
    position: absolute;
    z-index: 2;
    overflow-y: auto;
    overscroll-behavior: contain;
  }

  .altkart {
    margin-top: 10px;
  }
</style>
