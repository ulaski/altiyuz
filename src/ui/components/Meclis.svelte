<script lang="ts">
  /**
   * 600 sandalyelik yarım daire meclis grafiği. Sandalyeler açıya göre sıralanıp
   * verilen parti sırasıyla soldan sağa doldurulur; 301/360/400 eşikleri ışınsal çizgiyle gösterilir.
   * Açı sırasında küçük bir partinin payı bir sandalyeden dar bir ışın olur ve sıralar arasında dağınık görünür;
   * bu yüzden KUCUK ve altındaki partiler kendi ışınlarının ortasında toplu bir küme olarak yerleştirilir,
   * kümenin aldığı yerler komşu partilere ışının kalanından verilir.
   * `bolgeler` verilirse noktanın üstüne gelince (dokununca) milletvekilinin seçim bölgesi gösterilir;
   * aynı parti ve bölgenin noktaları birlikte belirir, `onvurgu` ile haritada da vurgulanabilir.
   */
  import { onMount } from 'svelte'
  import { partiKisa } from '../../lib/gorunum'
  import { t } from '../../lib/i18n.svelte'

  interface Dilim {
    id: string
    kisa: string
    renk: string
    sandalye: number
  }

  let {
    dilimler,
    esikler = [301, 360, 400],
    etiketli = true,
    bolgeler = [],
    bolgeAdi = (i: number) => String(i),
    onvurgu,
  }: {
    dilimler: Dilim[]
    esikler?: number[]
    etiketli?: boolean
    /** Meclis sırasındaki her sandalyenin seçim bölgesi (koltukBolgeleri) */
    bolgeler?: (number | null)[]
    bolgeAdi?: (i: number) => string
    onvurgu?: (i: number | null) => void
  } = $props()

  let svg: SVGSVGElement
  let figur: HTMLElement
  /** Üstüne gelinen sandalyenin meclis sırası */
  let aktif = $state<number | null>(null)

  const TOPLAM = 600
  const SATIR = 12
  const R_IC = 92
  const R_DIS = 200
  const CX = 210
  const CY = 206
  /** Bu kadar ve daha az sandalyeli parti toplu kümeye alınır (iki sıra boyu) */
  const KUCUK = 2 * SATIR

  // Sandalye konumları bir kez hesaplanır
  const konumlar = (() => {
    const yaricaplar = Array.from({ length: SATIR }, (_, i) => R_IC + ((R_DIS - R_IC) * i) / (SATIR - 1))
    const toplamR = yaricaplar.reduce((a, b) => a + b, 0)
    const adet = yaricaplar.map((r) => Math.round((TOPLAM * r) / toplamR))
    adet[SATIR - 1] += TOPLAM - adet.reduce((a, b) => a + b, 0)
    const out: { a: number; x: number; y: number }[] = []
    yaricaplar.forEach((r, s) => {
      const n = adet[s]
      for (let i = 0; i < n; i++) {
        const a = Math.PI * (1 - i / (n - 1))
        out.push({ a, x: CX + r * Math.cos(a), y: CY - r * Math.sin(a) })
      }
    })
    return out.sort((p, q) => q.a - p.a || p.x - q.x)
  })()
  const R_ORTA = (R_IC + R_DIS) / 2

  /**
   * Meclis sırasındaki k'ıncı sandalyenin konumu (konumlar içindeki indeks). Önce açı sırası; sonra küçük her
   * parti, ışınının ortanca açısında orta yarıçaptaki noktaya (uçtaki parti dış köşeye) en yakın kendi ve komşu
   * yerlerinden kümelenir.
   * Kümenin komşudan aldığı her yer için komşuya ışının kalanından (soldaki komşuya açısı büyük olanlar) verilir.
   */
  const sira = $derived.by(() => {
    const sahip = new Int16Array(TOPLAM).fill(-1)
    let n = 0
    dilimler.forEach((d, p) => {
      for (let i = 0; i < d.sandalye && n < TOPLAM; i++) sahip[n++] = p
    })
    const uzaklik = (i: number, x: number, y: number) => (konumlar[i].x - x) ** 2 + (konumlar[i].y - y) ** 2
    dilimler.forEach((d, p) => {
      if (d.sandalye < 2 || d.sandalye > KUCUK) return
      const bant: number[] = []
      for (let i = 0; i < TOPLAM; i++) if (sahip[i] === p) bant.push(i)
      if (bant.length < 2) return
      const sol = bant[0] > 0 ? sahip[bant[0] - 1] : -1
      const sag = bant[bant.length - 1] < TOPLAM - 1 ? sahip[bant[bant.length - 1] + 1] : -1
      // Ortadaki parti ışınının ortasında; uçtaki parti (komşusu tek) yarım dairenin dış köşesinde
      let mx: number
      let my: number
      if (sol < 0 || sag < 0) {
        const dis = bant.reduce((e, i) => (Math.hypot(konumlar[i].x - CX, konumlar[i].y - CY) > Math.hypot(konumlar[e].x - CX, konumlar[e].y - CY) ? i : e))
        ;({ x: mx, y: my } = konumlar[dis])
      } else {
        const a = konumlar[bant[bant.length >> 1]].a
        mx = CX + R_ORTA * Math.cos(a)
        my = CY - R_ORTA * Math.sin(a)
      }
      const aday: number[] = []
      for (let i = 0; i < TOPLAM; i++) {
        const o = sahip[i]
        if (o === p || (o >= 0 && (o === sol || o === sag))) aday.push(i)
      }
      aday.sort((i, j) => uzaklik(i, mx, my) - uzaklik(j, mx, my))
      const kume = new Set(aday.slice(0, bant.length))
      const soldan = [...kume].filter((i) => sahip[i] === sol && sol >= 0).length
      // Işının kümeye girmeyen yerleri komşulara: önce soldakine (açısı büyük olanlar)
      bant.filter((i) => !kume.has(i)).forEach((i, m) => (sahip[i] = m < soldan ? sol : sag))
      for (const i of kume) sahip[i] = p
    })
    const out: number[] = []
    dilimler.forEach((_, p) => {
      for (let i = 0; i < TOPLAM; i++) if (sahip[i] === p) out.push(i)
    })
    for (let i = 0; i < TOPLAM; i++) if (sahip[i] < 0) out.push(i)
    return out
  })
  /** Konum indeksinden meclis sırasına */
  const yer = $derived.by(() => {
    const r = new Int16Array(TOPLAM)
    sira.forEach((i, k) => (r[i] = k))
    return r
  })

  const sahipler = $derived.by(() => {
    const r: (string | null)[] = []
    for (const d of dilimler) for (let i = 0; i < d.sandalye && r.length < TOPLAM; i++) r.push(d.id)
    while (r.length < TOPLAM) r.push(null)
    return r
  })

  const secim = $derived.by(() => {
    if (aktif === null) return null
    const parti = sahipler[aktif]
    const bolge = bolgeler[aktif] ?? null
    if (!parti || bolge === null) return null
    let n = 0
    for (let i = 0; i < TOPLAM; i++) if (sahipler[i] === parti && bolgeler[i] === bolge) n++
    const toplam = dilimler.find((d) => d.id === parti)?.sandalye ?? 0
    const k = konumlar[sira[aktif]]
    return { parti, bolge, n, toplam, x: k.x / 420, y: k.y / 216 }
  })

  function vurgula(i: number | null) {
    if (i === aktif) return
    aktif = i
    onvurgu?.(i === null ? null : (bolgeler[i] ?? null))
  }

  /** İmlecin altındaki (en yakın) sandalye */
  /** Dokunmatikte basılan nokta: bırakınca az oynadıysa dokunma sayılır */
  let dokunus: { x: number; y: number } | null = null

  function enYakin(e: PointerEvent): number | null {
    const m = svg.getScreenCTM()
    if (!m) return null
    const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(m.inverse())
    let enIyi = -1
    let d = 81 // en fazla 9 birim uzaklık
    for (let i = 0; i < konumlar.length; i++) {
      const dx = konumlar[i].x - p.x
      const dy = konumlar[i].y - p.y
      const v = dx * dx + dy * dy
      if (v < d) {
        d = v
        enIyi = i
      }
    }
    if (enIyi < 0) return null
    const k = yer[enIyi]
    return bolgeler[k] != null ? k : null
  }

  onMount(() => {
    // Dokunmatikte grafiğin dışına dokununca ipucunu kapat
    const disari = (e: PointerEvent) => {
      if (aktif !== null && !figur.contains(e.target as Node)) vurgula(null)
    }
    document.addEventListener('pointerdown', disari)
    return () => {
      document.removeEventListener('pointerdown', disari)
      onvurgu?.(null)
    }
  })

  const renkler = $derived.by(() => {
    const r: string[] = []
    for (const d of dilimler) for (let i = 0; i < d.sandalye && r.length < TOPLAM; i++) r.push(d.renk)
    while (r.length < TOPLAM) r.push('var(--cizgi)')
    return r
  })

  function esikCizgisi(e: number) {
    const a = (konumlar[e - 1].a + konumlar[e].a) / 2
    const c = Math.cos(a)
    const s = Math.sin(a)
    return { x1: CX + (R_IC - 12) * c, y1: CY - (R_IC - 12) * s, x2: CX + (R_DIS + 10) * c, y2: CY - (R_DIS + 10) * s, a }
  }

  const ozetMetni = $derived(dilimler.filter((d) => d.sandalye > 0).map((d) => `${d.kisa} ${d.sandalye}`).join(', '))
</script>

<figure class="meclis" bind:this={figur}>
  <svg
    bind:this={svg}
    viewBox="0 0 420 216"
    role="img"
    aria-label={`${t('meclis.baslik')}: ${ozetMetni}`}
    class:etkilesimli={bolgeler.length > 0}
    onpointermove={(e) => {
      if (e.pointerType === 'mouse' && bolgeler.length) vurgula(enYakin(e))
    }}
    onpointerleave={(e) => {
      if (e.pointerType === 'mouse') vurgula(null)
    }}
    onpointerdown={(e) => {
      if (e.pointerType !== 'mouse') dokunus = { x: e.clientX, y: e.clientY }
    }}
    onpointerup={(e) => {
      // Dokunmatikte ipucu dokunup bırakınca açılır; kaydırmak için konan parmak açmaz (tarayıcı kaydırmaya
      // geçince pointercancel gelir)
      if (e.pointerType !== 'mouse' && dokunus && Math.hypot(e.clientX - dokunus.x, e.clientY - dokunus.y) < 10 && bolgeler.length)
        vurgula(enYakin(e))
      dokunus = null
    }}
    onpointercancel={() => (dokunus = null)}
  >
    {#each sira as j, i (i)}
      {@const k = konumlar[j]}
      <circle
        cx={k.x}
        cy={k.y}
        r="5.2"
        fill={renkler[i]}
        class:sonuk={secim !== null && !(sahipler[i] === secim.parti && bolgeler[i] === secim.bolge)}
      />
    {/each}
    {#each esikler as e (e)}
      {@const c = esikCizgisi(e)}
      <line x1={c.x1} y1={c.y1} x2={c.x2} y2={c.y2} class="esik" class:ana={e === 301} />
      {#if etiketli}
        <text
          x={CX + (R_DIS + 14) * Math.cos(c.a)}
          y={CY - (R_DIS + 14) * Math.sin(c.a)}
          text-anchor={Math.cos(c.a) < -0.05 ? 'end' : Math.cos(c.a) > 0.05 ? 'start' : 'middle'}
          class="esik-etiket">{e}</text
        >
      {/if}
    {/each}
    <text x={CX} y={CY - 18} text-anchor="middle" class="toplam">600</text>
  </svg>
  {#if secim}
    <div
      class="ipucu"
      role="status"
      style:left="{secim.x * 100}%"
      style:top="{secim.y * 100}%"
      style:--kay={secim.x < 0.25 ? '-12%' : secim.x > 0.75 ? '-88%' : '-50%'}
    >
      <b>{partiKisa(secim.parti)} · {bolgeAdi(secim.bolge)}</b>
      <span>{t('meclis.ipucuSayi', { n: secim.n, toplam: secim.toplam })}</span>
    </div>
  {/if}
</figure>

<style>
  .meclis {
    position: relative;
    margin: 0 auto;
    width: 100%;
    max-width: 520px;
  }

  svg {
    display: block;
    width: 100%;
    height: auto;
    overflow: visible;
  }

  circle {
    transition:
      fill 240ms var(--ease),
      opacity 160ms var(--ease);
  }

  circle.sonuk {
    opacity: 0.18;
  }

  svg.etkilesimli {
    cursor: crosshair;
    -webkit-tap-highlight-color: transparent;
  }

  .ipucu {
    position: absolute;
    z-index: 3;
    transform: translate(var(--kay), calc(-100% - 12px));
    display: grid;
    gap: 2px;
    padding: 8px 10px;
    background: var(--murekkep);
    color: var(--zemin);
    border-radius: var(--r-m);
    box-shadow: var(--golge);
    font-size: var(--t-13);
    white-space: nowrap;
    pointer-events: none;
  }

  .ipucu b {
    font-weight: 700;
  }

  .ipucu span {
    font-size: var(--t-12);
    opacity: 0.8;
  }

  .esik {
    stroke: var(--murekkep);
    stroke-width: 1;
    stroke-dasharray: 2 3;
    opacity: 0.55;
  }

  .esik.ana {
    stroke-width: 1.6;
    stroke-dasharray: none;
    opacity: 1;
  }

  .esik-etiket {
    font-size: 14px;
    fill: var(--ikincil);
    font-weight: 600;
  }

  .toplam {
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -0.03em;
    fill: var(--murekkep);
  }
</style>
