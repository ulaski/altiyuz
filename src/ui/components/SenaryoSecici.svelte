<script lang="ts">
  /**
   * Projeksiyonun ittifak senaryosu seçicisi (varsayimlar.json `senaryolar`). Her senaryonun Monte Carlo'su
   * ayrı çalışır; seçim sayfadaki bütün sonuçları o senaryonun uzlaşı meclisine çevirir.
   */
  import { durum, SENARYOLAR } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'

  const metin = (sn: (typeof SENARYOLAR)[number]) => (ceviri.dil === 'en' && sn.en ? sn.en : sn)

  /** Varsayımlarımız bölümüne kaydırır ve ittifak varsayımlarını açar (geniş ekranda bölüm kayan yan panelde). */
  function varsayimaGit(e: MouseEvent) {
    const hedef = document.getElementById('varsayimlar')
    if (!hedef) return
    e.preventDefault()
    hedef.querySelectorAll<HTMLDetailsElement>('details[data-grup="ittifak"]').forEach((d) => (d.open = true))
    const azHareket = matchMedia('(prefers-reduced-motion: reduce)').matches
    hedef.scrollIntoView({ behavior: azHareket ? 'auto' : 'smooth', block: 'start' })
    hedef.querySelector<HTMLElement>('summary')?.focus({ preventScroll: true })
  }
</script>

<div class="senaryo">
  <div class="satir">
    <span class="etiket" id="senaryo-etiket">{t('senaryo.baslik')}</span>
    <div class="dugmeler" role="group" aria-labelledby="senaryo-etiket">
      {#each SENARYOLAR as sn (sn.id)}
        <button aria-pressed={durum.senaryoId === sn.id} onclick={() => durum.senaryoSec(sn.id)} data-umami-event="senaryo" data-umami-event-senaryo={sn.id}>{metin(sn).ad}</button>
      {/each}
    </div>
  </div>
  <p class="aciklama" aria-live="polite">
    {metin(durum.senaryo).aciklama}
    <a href="#varsayimlar" onclick={varsayimaGit} data-umami-event="varsayim" data-umami-event-id="senaryo-linki">{t('senaryo.varsayim')}</a>
  </p>
</div>

<style>
  .senaryo {
    display: grid;
    gap: 6px;
  }

  .satir {
    display: grid;
    gap: 6px;
  }

  .etiket {
    font-size: var(--t-12);
    font-weight: 650;
    color: var(--ikincil);
  }

  .dugmeler {
    display: grid;
    grid-template-columns: 1fr 1fr;
    padding: 3px;
    background: var(--yuzey-2);
    border-radius: 11px;
  }

  button {
    min-height: 40px;
    padding: 4px 10px;
    border: 0;
    border-radius: 8px;
    background: none;
    font-size: var(--t-13);
    font-weight: 650;
    color: var(--ikincil);
    line-height: 1.2;
    transition:
      background 200ms var(--ease),
      color 200ms var(--ease);
  }

  button[aria-pressed='true'] {
    background: var(--secili);
    color: var(--murekkep);
    box-shadow: var(--golge);
  }

  .aciklama {
    font-size: var(--t-13);
    line-height: 1.4;
    color: var(--ikincil);
  }

  .aciklama a {
    color: var(--murekkep);
    text-decoration: underline;
    text-underline-offset: 2px;
  }

  @container ad-kabi (min-width: 560px) {
    .satir {
      grid-template-columns: auto minmax(0, 360px);
      align-items: center;
      gap: 12px;
    }
  }
</style>
