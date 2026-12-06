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

  {#if durum.linkGecersiz}
    <div class="uyari" role="status">
      <p>{t('link.gecersiz')}</p>
      <button onclick={() => (durum.linkGecersiz = false)} aria-label={t('kapat')}>×</button>
    </div>
  {/if}

  {#if durum.ilkEkranHazir}
    <!-- Bir bileşen hata verirse sayfa boş kalmasın -->
    <svelte:boundary onerror={(e) => console.error(e)}>
      <AnaGorunum />
      {#snippet failed()}
        <div class="hata" role="alert">
          <p>{t('hata.beklenmedik')}</p>
          <button onclick={() => (location.href = location.pathname)}>{t('hata.tekrar')}</button>
        </div>
      {/snippet}
    </svelte:boundary>
  {/if}

</main>


<style>
  /* Yatay telefonda çentik: kenar boşluğu en az güvenli alan kadar (viewport-fit=cover) */
  .icerik {
    padding: 0 max(16px, env(safe-area-inset-right)) 48px max(16px, env(safe-area-inset-left));
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 16px;
  }

  @media (min-width: 720px) {
    .icerik {
      padding: 0 max(24px, env(safe-area-inset-right)) 48px max(24px, env(safe-area-inset-left));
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

  .uyari {
    display: flex;
    gap: 12px;
    align-items: center;
    justify-content: space-between;
    margin-top: 12px;
    padding: 8px 8px 8px 16px;
    border: 1px solid var(--cizgi-guclu);
    border-radius: var(--r-m);
    background: var(--yuzey);
    font-size: var(--t-13);
  }

  .uyari button {
    width: 44px;
    height: 44px;
    border: 0;
    background: none;
    font-size: var(--t-20);
    color: var(--ikincil);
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
