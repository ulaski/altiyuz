<script lang="ts">
  /**
   * Ana görünüm (harita önde): harita ekranın ana yüzeyi. Telefonda harita en üstte, altında özet şeridi
   * ve sonuçlar; geniş ekranda harita solda sabit, sonuçlar sağ kenar çubuğunda.
   */
  import { onMount } from 'svelte'
  import { slide } from 'svelte/transition'
  import { durum } from '../../lib/durum.svelte'
  import BolgeDetay from '../components/BolgeDetay.svelte'
  import BolgeKarti from '../components/BolgeKarti.svelte'
  import CogunlukTablosu from '../components/CogunlukTablosu.svelte'
  import HaritaBolumu from '../components/HaritaBolumu.svelte'
  import KosulluSonuc from '../components/KosulluSonuc.svelte'
  import Manset from '../components/Manset.svelte'
  import SonucSeridi from '../components/SonucSeridi.svelte'
  import MeclisBolumu from '../components/MeclisBolumu.svelte'
  import PartiTablosu from '../components/PartiTablosu.svelte'
  import SimKontrolleri from '../components/SimKontrolleri.svelte'
  import Dagilim from '../components/Dagilim.svelte'
  import Yontem from '../components/Yontem.svelte'
  import AnketEgilimi from '../components/AnketEgilimi.svelte'
  import SonAnketler from '../components/SonAnketler.svelte'
  import EvEtkileri from '../components/EvEtkileri.svelte'

  /** Geniş ekran (≥1024): sabit kabuk. Harita solda yerinde durur, yalnızca sağ panel kayar. */
  let genis = $state(false)
  let kartHaritada = $state(true)
  let yan: HTMLElement

  onMount(() => {
    const mq = matchMedia('(min-width: 1024px)')
    genis = mq.matches
    const f = (e: MediaQueryListEvent) => (genis = e.matches)
    mq.addEventListener('change', f)
    return () => mq.removeEventListener('change', f)
  })

  // Geniş ekranda bölge seçilince ayrıntısı sağ panelin başında açılır; panel başa kaysın
  $effect(() => {
    if (genis && durum.secilenBolge !== null) yan?.scrollTo({ top: 0, behavior: 'smooth' })
  })
</script>

<div class="harita-once" aria-busy={durum.bayat}>
  <div class="sahne">
    <div class="sahne-manset"><Manset boyut="orta" /></div>
    <SonucSeridi />
    <div class="sahne-harita"><HaritaBolumu baslikli={false} detayli={!genis} doldur={genis} bind:kartHaritada /></div>
  </div>
  <aside class="yan" bind:this={yan}>
    {#if genis && durum.secilenBolge !== null && durum.veri}
      <div class="kutu secili-bolge" data-harita-alani transition:slide={{ duration: 220 }}>
        {#if !kartHaritada}
          <BolgeKarti i={durum.secilenBolge} />
        {/if}
        <BolgeDetay i={durum.secilenBolge} kisa baslikli={kartHaritada} />
      </div>
    {/if}
    {#if durum.mod === 'simulasyon'}
      <div class="kutu"><SimKontrolleri /></div>
    {/if}
    <div class="kutu"><MeclisBolumu /></div>
    <div class="kutu"><CogunlukTablosu /></div>
    <div class="kutu"><PartiTablosu sikisik /></div>
    <div class="kutu"><KosulluSonuc /></div>
    <div class="kutu"><Dagilim /></div>
    {#if durum.anketler}
      <div class="kutu"><AnketEgilimi /></div>
      <div class="kutu"><SonAnketler /></div>
      <div class="kutu"><EvEtkileri /></div>
    {/if}
    <div class="kutu"><Yontem /></div>
    {#if durum.mod === 'simulasyon'}
      <!-- Telefonda sürgüleri oynarken sonuç görünür kalsın -->
      <div class="alt-serit" aria-hidden="true"><SonucSeridi /></div>
    {/if}
  </aside>
</div>

<style>
  .harita-once {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 0;
    margin: 0 -16px;
  }

  .sahne {
    container: ad-kabi / inline-size;
    display: grid;
    gap: 12px;
    padding: 12px 16px 16px;
    background: var(--yuzey);
    border-bottom: 1px solid var(--cizgi);
  }

  .yan {
    display: grid;
  }

  .kutu {
    container: ad-kabi / inline-size;
    padding: 20px 16px;
    border-bottom: 1px solid var(--cizgi);
  }

  .alt-serit {
    position: sticky;
    bottom: 0;
    z-index: 12;
    padding: 10px 16px calc(10px + env(safe-area-inset-bottom));
    background: color-mix(in srgb, var(--yuzey) 94%, transparent);
    backdrop-filter: blur(10px);
    border-top: 1px solid var(--cizgi);
  }

  @media (min-width: 1024px) {
    .alt-serit {
      display: none;
    }

    /* Sabit kabuk: iki pano ekran yüksekliğinde; sayfa kaymaz */
    .harita-once {
      grid-template-columns: minmax(0, 1fr) 440px;
      margin: 0 -24px;
      height: calc(100dvh - var(--ust-y));
      grid-template-rows: minmax(0, 1fr);
    }

    .sahne {
      position: relative;
      display: flex;
      flex-direction: column;
      min-height: 0;
      overflow: hidden;
      padding: 20px 32px 16px;
      border-bottom: 0;
    }

    .sahne-harita {
      flex: 1 1 0;
      min-height: 0;
    }

    .sahne-manset {
      flex: none;
    }

    .yan {
      /* Görünmez başlıklar (position: absolute) panelin dışına taşıp sayfayı uzatmasın */
      position: relative;
      min-height: 0;
      overflow-y: auto;
      overscroll-behavior: contain;
      align-content: start;
      border-left: 1px solid var(--cizgi);
      background: var(--zemin);
    }

    .kutu {
      padding: 20px 24px;
    }

    .secili-bolge {
      display: grid;
      gap: 14px;
      background: var(--yuzey);
    }

    .secili-bolge :global(.detay) {
      border-top: 0;
      padding-top: 0;
    }
  }

  /* Kısa dizüstü ekranlarda manşeti sıkıştır, haritaya yer kalsın */
  @media (min-width: 1024px) and (max-height: 820px) {
    .sahne {
      gap: 8px;
      padding-top: 14px;
    }

    .sahne-manset :global(h1) {
      font-size: 1.5rem;
    }

    .sahne-manset :global(.alt) {
      font-size: var(--t-13);
    }
  }
</style>
