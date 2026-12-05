<script lang="ts">
  /**
   * Ana görünüm (harita önde): harita ekranın ana yüzeyi. Telefonda harita en üstte, altında özet şeridi
   * ve sonuçlar; geniş ekranda harita solda sabit, sonuçlar sağ kenar çubuğunda.
   */
  import { durum } from '../../lib/durum.svelte'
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
</script>

<div class="harita-once" aria-busy={durum.bayat}>
  <div class="sahne">
    <div class="sahne-manset"><Manset boyut="orta" /></div>
    <SonucSeridi />
    <HaritaBolumu baslikli={false} />
  </div>
  <aside class="yan">
    {#if durum.mod === 'simulasyon'}
      <div class="kutu"><SimKontrolleri /></div>
    {/if}
    <div class="kutu"><MeclisBolumu /></div>
    <div class="kutu"><CogunlukTablosu /></div>
    <div class="kutu"><PartiTablosu sikisik /></div>
    <div class="kutu"><KosulluSonuc /></div>
    <div class="kutu"><Dagilim /></div>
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

    .harita-once {
      grid-template-columns: minmax(0, 1fr) 440px;
      margin: 0 -24px;
      min-height: calc(100dvh - var(--ust-y));
    }

    .sahne {
      position: sticky;
      top: var(--ust-y);
      align-self: start;
      height: calc(100dvh - var(--ust-y));
      overflow: auto;
      padding: 24px 32px;
      border-bottom: 0;
      align-content: start;
    }

    .yan {
      border-left: 1px solid var(--cizgi);
      background: var(--zemin);
    }

    .kutu {
      padding: 20px 24px;
    }
  }
</style>
