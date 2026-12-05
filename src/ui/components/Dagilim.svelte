<script lang="ts">
  /** Öndeki bloğun simülasyonlardaki sandalye dağılımı (histogram), 301 ve 360 çizgileriyle. */
  import { durum } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { ittifakGoster, partiAd } from '../../lib/gorunum'

  let { blokId = null }: { blokId?: string | null } = $props()

  const oz = $derived(durum.aktif)
  const blok = $derived(
    oz
      ? (oz.bloklar.find((b) => b.id === blokId) ??
          [...oz.bloklar].sort((a, b) => b.olasilik[301] - a.olasilik[301])[0])
      : null,
  )

  const G = 600
  let genislik = $state(G)
  /** SVG ölçeklense de yazılar ekranda sabit boyutta kalsın */
  const olcek = $derived(G / Math.max(200, genislik))
  const ALT = $derived(8 + 14 * olcek)
  const Y = 150
  const KOVA = 4

  const veri = $derived.by(() => {
    if (!oz || !blok) return null
    const mc = oz.mc
    const K = mc.partiler.length
    const idx = blok.partiler.map((p) => mc.partiler.indexOf(p)).filter((k) => k >= 0)
    const toplam = new Int32Array(mc.tur)
    for (let s = 0; s < mc.tur; s++) {
      let v = 0
      for (const k of idx) v += mc.sandalye[s * K + k]
      toplam[s] = v
    }
    let min = 600
    let max = 0
    for (const v of toplam) {
      if (v < min) min = v
      if (v > max) max = v
    }
    const bas = Math.max(0, Math.min(Math.floor(min / KOVA) * KOVA, 280) - KOVA * 2)
    const son = Math.min(600, Math.max(Math.ceil((max + 1) / KOVA) * KOVA, 320) + KOVA * 2)
    const n = Math.ceil((son - bas) / KOVA)
    const kovalar = new Array(n).fill(0)
    for (const v of toplam) kovalar[Math.min(n - 1, Math.floor((v - bas) / KOVA))]++
    const enCok = Math.max(...kovalar)
    return { bas, son, kovalar, enCok }
  })

  const blokAdi = $derived(
    blok ? (blok.partiler.length === 1 && blok.id === blok.partiler[0] ? partiAd(blok.id) : ittifakGoster(blok.ad)) : '',
  )

  const x = (v: number) => (veri ? ((v - veri.bas) / (veri.son - veri.bas)) * G : 0)
  const eksen = $derived(
    veri ? [250, 300, 350, 400, 450, 200, 150].filter((v) => v > veri.bas + 8 && v < veri.son - 8).sort((a, b) => a - b) : [],
  )
</script>

{#if oz && blok && veri}
  <section class="dagilim" aria-labelledby="dagilim-baslik">
    <h2 id="dagilim-baslik" class="bolum-baslik">{t('dagilim.baslik', { ittifak: blokAdi })}</h2>
    <p class="bolum-aciklama">{t('dagilim.aciklama', { tur: ceviri.sayi(oz.mc.tur), ittifak: blokAdi })}</p>
    <svg bind:clientWidth={genislik} style:--olcek={olcek} viewBox="0 0 {G} {Y + ALT}" role="img" aria-label={t('cogunluk.ortanca', { s: Math.round(blok.sandalye.medyan) })}>
      {#each veri.kovalar as c, i (i)}
        {@const v0 = veri.bas + i * KOVA}
        {@const h = (c / veri.enCok) * (Y - 18)}
        <rect
          x={x(v0) + 0.5}
          y={Y - h}
          width={Math.max(0.5, x(v0 + KOVA) - x(v0) - 1)}
          height={h}
          class:cogunluk={v0 >= 301}
        />
      {/each}
      <line x1="0" x2={G} y1={Y} y2={Y} class="taban" />
      {#each [301, 360] as e (e)}
        {#if e > veri.bas && e < veri.son}
          <line x1={x(e)} x2={x(e)} y1="0" y2={Y} class="esik" class:ana={e === 301} />
          <text x={x(e) + 4} y={12 * olcek} class="esik-etiket">{e}</text>
        {/if}
      {/each}
      {#each eksen as v (v)}
        <text x={x(v)} y={Y + 4 + 12 * olcek} text-anchor="middle" class="eksen">{v}</text>
      {/each}
    </svg>
    <p class="ozet">
      <b>{ceviri.yuzdeEtiket(blok.olasilik[301])}</b> ≥ 301 · {t('cogunluk.ortanca', { s: Math.round(blok.sandalye.medyan) })}
    </p>
  </section>
{/if}

<style>
  .dagilim {
    display: grid;
    gap: 6px;
  }

  svg {
    display: block;
    width: 100%;
    height: auto;
    margin-top: 6px;
  }

  rect {
    fill: var(--cizgi-guclu);
    transition:
      y 300ms var(--ease),
      height 300ms var(--ease);
  }

  rect.cogunluk {
    fill: var(--murekkep);
  }

  .taban {
    stroke: var(--cizgi-guclu);
  }

  .esik {
    stroke: var(--murekkep);
    stroke-dasharray: 3 3;
    opacity: 0.6;
  }

  .esik.ana {
    stroke-dasharray: none;
    opacity: 1;
    stroke-width: 1.5;
  }

  .esik-etiket {
    font-size: calc(12px * var(--olcek, 1));
    font-weight: 700;
    fill: var(--murekkep);
  }

  .eksen {
    font-size: calc(12px * var(--olcek, 1));
    fill: var(--ikincil);
  }

  .ozet {
    font-size: var(--t-13);
    color: var(--ikincil);
  }

  .ozet b {
    color: var(--murekkep);
  }
</style>
