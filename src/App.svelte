<script lang="ts">
  import { durum } from './lib/durum.svelte'
  import { ceviri, t } from './lib/i18n.svelte'
  import { tema } from './lib/tema.svelte'
  import Ust from './ui/components/Ust.svelte'
  import AnaGorunum from './ui/views/AnaGorunum.svelte'

  tema.baslat()
  durum.baslat()

  $effect(() => {
    document.documentElement.lang = ceviri.dil
    document.title = t('urun.baslik')
  })

  const hata = $derived(durum.yuklemeHatasi || (durum.mod === 'projeksiyon' ? durum.projeksiyonHata : durum.simHata))
</script>

<Ust />

<main class="icerik">
  {#if hata}
    <div class="hata" role="alert">
      <p>{t('hata.genel', { mesaj: hata })}</p>
      <button onclick={() => location.reload()}>{t('hata.tekrar')}</button>
    </div>
  {/if}

  {#if durum.veri}
    <AnaGorunum />
  {/if}

</main>


<style>
  .icerik {
    padding: 0 16px 48px;
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 16px;
  }

  @media (min-width: 720px) {
    .icerik {
      padding: 0 24px 48px;
    }
  }

  /* Geniş ekranda sabit kabuk: sayfa kaymaz, yalnızca sağ panel kayar */
  @media (min-width: 1024px) {
    .icerik {
      padding-bottom: 0;
    }
  }

  .hata {
    display: flex;
    gap: 12px;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    border-radius: var(--r-m);
    background: var(--hata-zemin);
    color: var(--hata);
    font-size: var(--t-15);
  }

  .hata button {
    height: 44px;
    padding: 0 14px;
    border: 1px solid currentColor;
    border-radius: var(--r-m);
    background: none;
    color: inherit;
    font-weight: 650;
  }
</style>
