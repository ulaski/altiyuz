<script lang="ts">
  /**
   * Kıl payı bölgeler: meclis grafiğindeki simülasyonda son sandalyenin en az ek oyla el değiştireceği bölgeler.
   * Satıra basınca bölge seçilir (haritada yakınlaşır, D'Hondt hesabı bölge ayrıntısında).
   */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { dhondtAnaliz } from '../../lib/dhondtAnaliz'
  import { ceviri, t } from '../../lib/i18n.svelte'

  const ILK = 8
  let tumu = $state(false)

  const satirlar = $derived.by(() => {
    const o = durum.aktifOylar
    const v = durum.veri
    if (!o || !v) return []
    const K = o.partiler.length
    return v.bolgeler
      .map((b, i) => {
        const oy = o.bolgeOy.subarray(i * K, (i + 1) * K)
        const kp = dhondtAnaliz(oy, o.gecti, b.sandalye).kilPayi
        let gecerli = 0
        for (let k = 0; k < K; k++) gecerli += oy[k]
        return kp ? { i, ad: b.ad, kazanan: o.partiler[kp.k], kaybeden: o.partiler[kp.kimden], gereken: kp.gereken, oran: kp.gereken / gecerli } : null
      })
      .filter((x) => x !== null)
      .sort((a, b) => a.gereken - b.gereken)
  })

  const gosterilen = $derived(tumu ? satirlar : satirlar.slice(0, ILK))
  const kisa = (id: string) => partiHaritasi[id]?.kisa ?? id
</script>

{#if satirlar.length}
  <section class="kil" class:soluk={durum.bayat} aria-labelledby="kil-baslik">
    <h2 id="kil-baslik" class="bolum-baslik">{t('kilpayi.baslik')}</h2>
    <p class="bolum-aciklama">{t('kilpayi.aciklama')}</p>
    <ol>
      {#each gosterilen as r (r.i)}
        <li>
          <button type="button" onclick={() => (durum.secilenBolge = r.i)}>
            <span class="ad">{r.ad}</span>
            <span class="kim">
              <i style:background={partiHaritasi[r.kazanan]?.renk}></i>
              {t('kilpayi.satir', { p: kisa(r.kazanan), k: kisa(r.kaybeden) })}
              <i class="kaybeden" style:background={partiHaritasi[r.kaybeden]?.renk}></i>
            </span>
            <span class="oy">
              <b>{t('kilpayi.oy', { o: ceviri.sayi(r.gereken) })}</b>
              <small>{ceviri.yuzdeEtiket(r.oran, 2)}</small>
            </span>
          </button>
        </li>
      {/each}
    </ol>
    {#if satirlar.length > ILK}
      <button type="button" class="dugme-metin" aria-expanded={tumu} onclick={() => (tumu = !tumu)}>
        {tumu ? t('kilpayi.daha') : t('kilpayi.tumu', { n: satirlar.length })}
      </button>
    {/if}
  </section>
{/if}

<style>
  .kil {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 6px;
    transition: opacity 250ms var(--ease);
  }

  .kil.soluk {
    opacity: 0.55;
  }

  ol {
    list-style: none;
    margin: 4px 0 0;
    padding: 0;
  }

  li + li {
    border-top: 1px solid var(--cizgi);
  }

  li button {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto;
    grid-template-areas: 'ad oy' 'kim oy';
    column-gap: 12px;
    width: 100%;
    min-height: 52px;
    padding: 7px 0;
    border: 0;
    background: none;
    color: inherit;
    font: inherit;
    text-align: left;
    cursor: pointer;
  }

  li button:hover .ad {
    text-decoration: underline;
    text-decoration-color: var(--cizgi-guclu);
    text-underline-offset: 3px;
  }

  .ad {
    grid-area: ad;
    font-weight: 600;
    font-size: var(--t-15);
  }

  .kim {
    grid-area: kim;
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: var(--t-13);
    color: var(--ikincil);
  }

  .kim i {
    flex: none;
    width: 10px;
    height: 10px;
    border-radius: 3px;
  }

  .kim i.kaybeden {
    opacity: 0.55;
  }

  .oy {
    grid-area: oy;
    align-self: center;
    text-align: right;
    font-variant-numeric: tabular-nums;
    line-height: 1.2;
  }

  .oy b {
    display: block;
    font-weight: 700;
    font-size: var(--t-15);
  }

  .oy small {
    font-size: var(--t-12);
    color: var(--ikincil);
  }

  .dugme-metin {
    justify-self: start;
    min-height: 44px;
    padding: 0;
    border: 0;
    background: none;
    color: var(--murekkep);
    font: inherit;
    font-size: var(--t-13);
    font-weight: 600;
    text-decoration: underline;
    text-decoration-color: var(--cizgi-guclu);
    text-underline-offset: 3px;
    cursor: pointer;
  }

  .dugme-metin:hover {
    text-decoration-color: currentColor;
  }
</style>
