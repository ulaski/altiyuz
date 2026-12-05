<script lang="ts">
  /** Barajın eşiğindeki partiler geçerse / geçemezse öndeki bloğun çoğunluk ihtimali. */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { ittifakGoster, partiAd } from '../../lib/gorunum'

  let { adet = 2 }: { adet?: number } = $props()

  const oz = $derived(durum.aktif)
  const onde = $derived(oz ? [...oz.bloklar].sort((a, b) => b.olasilik[301] - a.olasilik[301])[0] : null)
  const kosullar = $derived(oz ? oz.kosullar.slice(0, adet) : [])
</script>

{#if oz && onde}
  <section class="kosul" class:soluk={durum.bayat} aria-labelledby="kosul-baslik">
    <h2 id="kosul-baslik" class="bolum-baslik">{t('kosul.baslik')}</h2>
    {#if kosullar.length === 0}
      <p class="bolum-aciklama">{t('kosul.yok')}</p>
    {:else}
      <p class="bolum-aciklama">{t('kosul.aciklama')}</p>
      {#each kosullar as k (k.parti)}
        {@const p = partiHaritasi[k.parti]}
        <div class="kart">
          <p class="soru">
            <i style:background={p?.renk}></i>
            {t('kosul.gecme', { parti: p ? partiAd(k.parti) : k.parti, p: ceviri.yuzde(k.pGecti) })}
          </p>
          <div class="iki">
            {#each [{ e: t('kosul.gecerse'), b: k.gecerse }, { e: t('kosul.gecmezse'), b: k.gecmezse }] as d (d.e)}
              <div class="yan">
                <span class="etiket">{d.e}</span>
                {#if d.b}
                  <b>{ceviri.yuzdeEtiket(d.b.olasilik[301])}</b>
                  <span class="aciklama">{t('kosul.satir', { ittifak: ittifakGoster(onde.ad) })}</span>
                  <span class="aciklama">{t('cogunluk.ortanca', { s: Math.round(d.b.sandalye.medyan) })}</span>
                {:else}
                  <b>–</b>
                {/if}
              </div>
            {/each}
          </div>
        </div>
      {/each}
    {/if}
  </section>
{/if}

<style>
  .kosul.soluk {
    opacity: 0.6;
  }

  .kosul {
    transition: opacity 250ms var(--ease);
    display: grid;
    gap: 10px;
  }

  .kart {
    display: grid;
    gap: 10px;
    padding-top: 12px;
    border-top: 1px solid var(--cizgi);
  }

  .soru {
    font-weight: 650;
    display: flex;
    gap: 8px;
    align-items: center;
  }

  .soru i {
    width: 10px;
    height: 10px;
    border-radius: 3px;
    flex: none;
  }

  .iki {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }

  .yan {
    display: grid;
    gap: 2px;
    padding: 12px;
    border-radius: var(--r-m);
    background: var(--yuzey-2);
  }

  .etiket {
    font-size: var(--t-12);
    font-weight: 650;
    color: var(--ikincil);
  }

  .yan b {
    font-size: var(--t-24);
    font-weight: 800;
    letter-spacing: -0.02em;
  }

  .aciklama {
    font-size: var(--t-12);
    color: var(--ikincil);
    line-height: 1.35;
  }
</style>
