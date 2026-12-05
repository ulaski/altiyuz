<script lang="ts">
  /** İlk bakışta cevap: öndeki bloğun çoğunluk ihtimali ve sonucu en çok belirleyen belirsizlik. */
  import { durum, etki, partiHaritasi, PROJEKSIYON_TARIHI } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { ittifakGoster, partiAd } from '../../lib/gorunum'

  let { boyut = 'buyuk' }: { boyut?: 'buyuk' | 'orta' } = $props()

  const oz = $derived(durum.aktif)
  const onde = $derived(oz ? [...oz.bloklar].sort((a, b) => b.olasilik[301] - a.olasilik[301])[0] : null)
  const belirleyen = $derived(oz?.kosullar[0] && etki(oz.kosullar[0]) >= 0.1 ? oz.kosullar[0] : null)
  const hesaplaniyor = $derived(durum.mod === 'simulasyon' ? durum.simHesaplaniyor && !oz : !oz)
  /** Simülasyon modunda aynı ittifakın projeksiyondaki çoğunluk ihtimali (karşılaştırma için) */
  const projeksiyonda = $derived.by(() => {
    if (durum.mod !== 'simulasyon' || !onde || !durum.projeksiyon) return null
    const b = durum.projeksiyon.bloklar.find((x) => x.id === onde.id)
    return b ? b.olasilik[301] : null
  })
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
      <span>{t('ozet.guncelleniyor')}</span>
    {/if}
  </p>
  {#if hesaplaniyor || !onde}
    <h1 class="bekle">{t('yukleniyor')}</h1>
  {:else}
    <h1 class:soluk={durum.bayat}>
      {#if onde.olasilik[301] >= 0.01}
        {@html t('ozet.cogunluk', { ittifak: onde.partiler.length === 1 && onde.id === onde.partiler[0] ? partiAd(onde.id) : ittifakGoster(onde.ad), p: `<em>${ceviri.yuzde(onde.olasilik[301])}</em>` })}
      {:else}
        {t('ozet.cogunlukYok')}
      {/if}
    </h1>
    {#if projeksiyonda !== null}
      <p class="karsi">{t('ozet.projeksiyonda', { p: ceviri.yuzde(projeksiyonda) })}</p>
    {/if}
    {#if belirleyen}
      <p class="alt">{t('ozet.belirleyen', { parti: partiHaritasi[belirleyen.parti] ? partiAd(belirleyen.parti) : belirleyen.parti })}</p>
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
    background: linear-gradient(transparent 62%, color-mix(in srgb, var(--murekkep) 12%, transparent) 62%);
  }

  h1 {
    transition: opacity 250ms var(--ease);
  }

  h1.soluk {
    opacity: 0.55;
  }

  .karsi {
    font-size: var(--t-13);
    font-weight: 600;
    color: var(--ikincil);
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
