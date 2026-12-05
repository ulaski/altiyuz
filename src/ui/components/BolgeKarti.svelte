<script lang="ts">
  /**
   * Haritada seçilen bölge için mini kart: bölgenin milletvekilleri nokta nokta, partilere göre.
   * Noktalar beklenen sandalyelerin en büyük kalan yöntemiyle bölge sandalye sayısına yuvarlanmasıdır.
   */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { partiAd, partiKisa } from '../../lib/gorunum'
  import { ceviri, t } from '../../lib/i18n.svelte'

  let { i }: { i: number } = $props()

  const bolge = $derived(durum.veri!.bolgeler[i])

  const dagilim = $derived.by(() => {
    const oz = durum.aktif
    const m = durum.aktifMerkez
    const n = bolge.sandalye
    let ids: string[] = []
    let beklenen: number[] = []
    let birinci: number[] = []
    if (oz) {
      const K = oz.mc.partiler.length
      ids = oz.mc.partiler
      beklenen = ids.map((_, k) => oz.mc.bolgeOrtSandalye[i * K + k])
      birinci = ids.map((_, k) => oz.mc.bolgeBirincilik[i * K + k])
    } else if (m) {
      const K = m.partiler.length
      ids = m.partiler
      beklenen = ids.map((_, k) => m.bolgeSandalye[i * K + k])
      birinci = ids.map(() => NaN)
    }
    const taban = beklenen.map(Math.floor)
    let kalan = n - taban.reduce((a, b) => a + b, 0)
    const sira = beklenen.map((v, k) => k).sort((a, b) => beklenen[b] - Math.floor(beklenen[b]) - (beklenen[a] - Math.floor(beklenen[a])))
    for (const k of sira) {
      if (kalan <= 0) break
      taban[k]++
      kalan--
    }
    return ids
      .map((id, k) => ({ id, vekil: taban[k], beklenen: beklenen[k], birinci: birinci[k] }))
      .filter((p) => p.vekil > 0 || p.birinci >= 0.05)
      .sort((a, b) => b.vekil - a.vekil || b.beklenen - a.beklenen)
  })

  const noktalar = $derived(dagilim.flatMap((p) => Array.from({ length: p.vekil }, () => p.id)))
</script>

<div class="bolge-karti">
  <div class="ust">
    <div>
      <h3>{bolge.ad}</h3>
      <p>{t('bolge.sandalye', { s: bolge.sandalye })} · {t('bolge.beklenenDagilim')}</p>
    </div>
    <button class="kapat" onclick={() => (durum.secilenBolge = null)} aria-label={t('bolge.kapat')}>
      <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"
        ><path d="M5 5l10 10M15 5L5 15" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" /></svg
      >
    </button>
  </div>

  <div class="noktalar" role="img" aria-label={dagilim.filter((p) => p.vekil).map((p) => `${partiAd(p.id)} ${p.vekil}`).join(', ')}>
    {#each noktalar as id, k (k)}
      <span class="nokta" style:background={partiHaritasi[id]?.renk} style:animation-delay="{Math.min(k, 40) * 18}ms"></span>
    {/each}
  </div>

  <ul class="liste">
    {#each dagilim as p (p.id)}
      <li>
        <i style:background={partiHaritasi[p.id]?.renk}></i>
        <span class="ad" title={partiAd(p.id)}>{partiKisa(p.id)}</span>
        <b>{p.vekil}</b>
        {#if !Number.isNaN(p.birinci)}
          <span class="birinci">{t('bolge.birinciKisa', { p: ceviri.yuzdeEtiket(p.birinci) })}</span>
        {/if}
      </li>
    {/each}
  </ul>
</div>

<style>
  .bolge-karti {
    display: grid;
    gap: 10px;
  }

  .ust {
    display: flex;
    justify-content: space-between;
    align-items: start;
    gap: 8px;
  }

  h3 {
    font-size: var(--t-17);
    font-weight: 750;
    letter-spacing: -0.01em;
  }

  .ust p {
    font-size: var(--t-12);
    color: var(--ikincil);
  }

  .kapat {
    width: 44px;
    height: 44px;
    margin: -10px -10px -8px 0;
    display: grid;
    place-items: center;
    border: 0;
    background: none;
    border-radius: var(--r-m);
    color: var(--ikincil);
    flex: none;
  }

  .kapat:hover {
    background: var(--yuzey-2);
    color: var(--murekkep);
  }

  .noktalar {
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }

  .nokta {
    width: 14px;
    height: 14px;
    border-radius: 50%;
    animation: belir 320ms var(--ease) both;
    box-shadow: inset 0 0 0 1px rgb(0 0 0 / 0.08);
  }

  @keyframes belir {
    from {
      opacity: 0;
      transform: scale(0.3);
    }
  }

  .liste {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 4px 12px;
    font-size: var(--t-13);
  }

  .liste li {
    display: grid;
    grid-template-columns: 10px minmax(0, 1fr) auto;
    column-gap: 6px;
    align-items: center;
  }

  .liste i {
    width: 10px;
    height: 10px;
    border-radius: 3px;
  }

  .ad {
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .liste b {
    font-weight: 750;
  }

  .birinci {
    grid-column: 2 / -1;
    font-size: var(--t-12);
    color: var(--ikincil);
  }
</style>
