<script lang="ts">
  /** İlk bakışta cevap: öndeki bloğun çoğunluk ihtimali ve sonucu en çok belirleyen belirsizlik. */
  import { durum, etki, partiHaritasi, PROJEKSIYON_TARIHI } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'

  let { boyut = 'buyuk' }: { boyut?: 'buyuk' | 'orta' } = $props()

  const oz = $derived(durum.aktif)
  const onde = $derived(oz ? [...oz.bloklar].sort((a, b) => b.olasilik[301] - a.olasilik[301])[0] : null)
  const belirleyen = $derived(oz?.kosullar[0] && etki(oz.kosullar[0]) >= 0.1 ? oz.kosullar[0] : null)
  const hesaplaniyor = $derived(durum.mod === 'simulasyon' ? durum.simHesaplaniyor && !oz : !oz)
</script>

<div class="manset {boyut}" aria-live="polite">
  <p class="meta">
    {#if durum.mod === 'projeksiyon'}
      {t('ozet.tarih', { tarih: ceviri.tarih(PROJEKSIYON_TARIHI), tur: ceviri.sayi(oz?.mc.tur ?? 5000) })}
    {:else}
      {t('ozet.simTarih', { tur: ceviri.sayi(oz?.mc.tur ?? 3000) })}
    {/if}
    {#if durum.mod === 'simulasyon' && durum.simHesaplaniyor}
      <span class="nabiz" aria-hidden="true"></span>
    {/if}
  </p>
  {#if hesaplaniyor || !onde}
    <h1 class="bekle">{t('yukleniyor')}</h1>
  {:else}
    <h1>
      {#if onde.olasilik[301] >= 0.01}
        {@html t('ozet.cogunluk', { ittifak: onde.ad, p: `<em>${ceviri.yuzde(onde.olasilik[301])}</em>` })}
      {:else}
        {t('ozet.cogunlukYok')}
      {/if}
    </h1>
    {#if belirleyen}
      <p class="alt">{t('ozet.belirleyen', { parti: partiHaritasi[belirleyen.parti]?.kisa ?? belirleyen.parti })}</p>
    {/if}
  {/if}
</div>

<style>
  .manset {
    display: grid;
    gap: 6px;
  }

  .meta {
    font-size: var(--t-13);
    color: var(--ikincil);
    display: flex;
    align-items: center;
    gap: 8px;
  }

  h1 {
    font-size: clamp(1.625rem, 1.2rem + 1.8vw, 2.5rem);
    font-weight: 780;
    letter-spacing: -0.025em;
    line-height: 1.1;
    max-width: 22ch;
  }

  .orta h1 {
    font-size: clamp(1.375rem, 1.1rem + 1vw, 1.875rem);
  }

  h1 :global(em) {
    font-style: normal;
    font-weight: 850;
    background: linear-gradient(transparent 62%, rgb(22 24 29 / 0.1) 62%);
  }

  h1.bekle {
    color: var(--soluk);
  }

  .alt {
    font-size: var(--t-15);
    color: var(--ikincil);
    max-width: 52ch;
  }

  .nabiz {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--murekkep);
    animation: nabiz 900ms var(--ease) infinite alternate;
  }

  @keyframes nabiz {
    from {
      opacity: 0.2;
    }
    to {
      opacity: 0.9;
    }
  }
</style>
