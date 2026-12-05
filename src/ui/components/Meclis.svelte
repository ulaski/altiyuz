<script lang="ts">
  /**
   * 600 sandalyelik yarım daire meclis grafiği. Sandalyeler açıya göre sıralanıp
   * verilen parti sırasıyla soldan sağa doldurulur; 301/360/400 eşikleri ışınsal çizgiyle gösterilir.
   */
  import { t } from '../../lib/i18n.svelte'

  interface Dilim {
    id: string
    kisa: string
    renk: string
    sandalye: number
  }

  let { dilimler, esikler = [301, 360, 400], etiketli = true }: {
    dilimler: Dilim[]
    esikler?: number[]
    etiketli?: boolean
  } = $props()

  const TOPLAM = 600
  const SATIR = 12
  const R_IC = 92
  const R_DIS = 200
  const CX = 210
  const CY = 206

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

<figure class="meclis">
  <svg viewBox="0 0 420 216" role="img" aria-label={`${t('meclis.baslik')}: ${ozetMetni}`}>
    {#each konumlar as k, i (i)}
      <circle cx={k.x} cy={k.y} r="5.2" fill={renkler[i]} />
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
</figure>

<style>
  .meclis {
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
    transition: fill 240ms var(--ease);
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
    font-size: 11px;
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
