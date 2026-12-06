<script lang="ts">
  /**
   * Kıl payı bölgeler, bütün simülasyonlardan (bkz. lib/kilPayi.ts): son sandalyesi partiler arasında en çok gidip
   * gelen bölgeler ve çekişen partilerin ortalama sandalyeleri. Satıra basınca bölge seçilir; tek simülasyonun
   * D'Hondt hesabı ("bir sandalye daha için gereken oy") bölge ayrıntısında kalır.
   */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { haritayaGit } from '../../lib/haritayaGit'
  import { belirsizBolgeler } from '../../lib/kilPayi'

  const ILK = 8
  let tumu = $state(false)

  const satirlar = $derived.by(() => {
    const mc = durum.aktif?.mc
    const v = durum.veri
    if (!mc || !v) return []
    return belirsizBolgeler(mc.bolgeOrtSandalye, mc.partiler, v.bolgeler.length).map((r) => ({
      ...r,
      ad: v.bolgeler[r.i].ad,
      sandalye: v.bolgeler[r.i].sandalye,
    }))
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
          <button type="button" onclick={() => (durum.bolgeSec(r.i, 'kilpayi'), haritayaGit())}>
            <span class="ad">{r.ad}</span>
            <span class="kim">
              {#each r.partiler as p, j (p.id)}
                {#if j > 0}<span class="ayrac" aria-hidden="true">·</span>{/if}
                <span class="parti"><i style:background={partiHaritasi[p.id]?.renk}></i>{kisa(p.id)} {ceviri.sayi(p.ort, 1)}</span>
              {/each}
            </span>
            <span class="oy">
              <b>{r.sandalye}</b>
              <small>{t('kilpayi.sandalye')}</small>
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

  .kim {
    flex-wrap: wrap;
    column-gap: 6px;
  }

  .parti {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-variant-numeric: tabular-nums;
  }

  .kim i {
    flex: none;
    width: 10px;
    height: 10px;
    border-radius: 3px;
  }

  .ayrac {
    color: var(--cizgi-guclu);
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
