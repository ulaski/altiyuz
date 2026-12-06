<script lang="ts">
  /**
   * Ana görünüm (harita önde): harita ekranın ana yüzeyi. Telefonda harita en üstte, altında özet şeridi
   * ve sonuçlar; geniş ekranda harita solda sabit, sonuçlar sağ kenar çubuğunda.
   *
   * Telefonda simülasyon: kontroller sonuç şeridinin hemen altında, haritanın üstünde (kullanıcının işi sürgüler).
   * Alttaki yapışkan şerit sonucu, üstteki şerit ekrandan çıkınca gösterir; toplam %100 değilse "100'e tamamla" ve
   * her zaman "Paylaş" düğmesi taşır.
   */
  import { onMount } from 'svelte'
  import { slide } from 'svelte/transition'
  import { durum } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { paylas } from '../../lib/paylas.svelte'
  import BolgeDetay from '../components/BolgeDetay.svelte'
  import BolgeKarti from '../components/BolgeKarti.svelte'
  import CogunlukTablosu from '../components/CogunlukTablosu.svelte'
  import HaritaBolumu from '../components/HaritaBolumu.svelte'
  import SonucSeridi from '../components/SonucSeridi.svelte'
  import SenaryoSecici from '../components/SenaryoSecici.svelte'
  import MeclisBolumu from '../components/MeclisBolumu.svelte'
  import PartiTablosu from '../components/PartiTablosu.svelte'
  import SimKontrolleri from '../components/SimKontrolleri.svelte'
  import KilPayi from '../components/KilPayi.svelte'
  import Yontem from '../components/Yontem.svelte'
  import Varsayimlarimiz from '../components/Varsayimlarimiz.svelte'
  import TahminGecmisi from '../components/TahminGecmisi.svelte'
  import AnketEgilimi from '../components/AnketEgilimi.svelte'
  import SonAnketler from '../components/SonAnketler.svelte'
  import EvEtkileri from '../components/EvEtkileri.svelte'

  /** Geniş ekran (≥1024): sabit kabuk. Harita solda yerinde durur, yalnızca sağ panel kayar. */
  // İlk çizimden doğru: simülasyon kontrolleri geniş ekranda sağ panelde, telefonda üstte; yer değiştirip kaymasın
  let genis = $state(matchMedia('(min-width: 1024px)').matches)
  let kartHaritada = $state(true)
  let yan: HTMLElement
  let ustSerit: HTMLElement
  let ustSeritGorunur = $state(true)
  let altSeritY = $state(0)

  const toplamUyari = $derived(durum.mod === 'simulasyon' && Math.abs(durum.simToplam - 100) > 0.05)
  const altSeritAcik = $derived(durum.mod === 'simulasyon' && !genis && (!ustSeritGorunur || toplamUyari))

  onMount(() => {
    const mq = matchMedia('(min-width: 1024px)')
    genis = mq.matches
    const f = (e: MediaQueryListEvent) => (genis = e.matches)
    mq.addEventListener('change', f)
    // Üstteki sonuç şeridi ekranda mı (yapışkan üst çubuğun altında kalan kısım görünmüş sayılmaz)
    const ustY = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--ust-y')) || 0
    const gozcu = new IntersectionObserver(([g]) => (ustSeritGorunur = g.isIntersecting), { rootMargin: `-${ustY}px 0px 0px 0px` })
    gozcu.observe(ustSerit)
    return () => {
      mq.removeEventListener('change', f)
      gozcu.disconnect()
    }
  })

  // Bildirim (Ust.svelte) alt şeridin üstünde çıksın
  $effect(() => {
    document.documentElement.style.setProperty('--alt-serit-y', altSeritAcik ? `${altSeritY}px` : '0px')
  })

  // Geniş ekranda bölge seçilince ayrıntısı sağ panelin başında açılır; panel başa kaysın
  $effect(() => {
    if (genis && durum.secilenBolge !== null) yan?.scrollTo({ top: 0, behavior: 'smooth' })
  })
</script>

<h1 class="gorunmez">{t('urun.baslik')}</h1>
<div class="harita-once" aria-busy={durum.bayat}>
  <div class="sahne">
    {#if durum.mod === 'projeksiyon'}<SenaryoSecici />{/if}
    <div bind:this={ustSerit}><SonucSeridi damgali /></div>
    {#if durum.mod === 'simulasyon' && !genis}
      <div class="sahne-sim"><SimKontrolleri /></div>
    {/if}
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
    {#if durum.mod === 'simulasyon' && genis}
      <div class="kutu"><SimKontrolleri /></div>
    {/if}
    <div class="kutu"><MeclisBolumu /></div>
    <div class="kutu"><CogunlukTablosu /></div>
    <div class="kutu"><PartiTablosu sikisik /></div>
    <div class="kutu"><KilPayi /></div>
    {#if durum.anketler}
      <div class="kutu"><AnketEgilimi /></div>
      <div class="kutu"><SonAnketler /></div>
      <div class="kutu"><EvEtkileri /></div>
    {/if}
    <div class="kutu"><TahminGecmisi /></div>
    <div class="kutu"><Varsayimlarimiz /></div>
    <div class="kutu"><Yontem /></div>
  </aside>
  {#if altSeritAcik}
    <!-- Telefonda sürgüleri oynarken sonuç görünür kalsın. .harita-once'nin çocuğu: yapışkanlık bütün sayfada geçerli -->
    <div class="alt-serit" class:ust-uste={!ustSeritGorunur && !toplamUyari} bind:clientHeight={altSeritY}>
      {#if !ustSeritGorunur}<div aria-hidden="true"><SonucSeridi /></div>{/if}
      <div class="alt-arac">
        {#if toplamUyari}
          <b class="alt-toplam">{t('sim.toplam', { t: ceviri.sayi(durum.simToplam, 1) })}</b>
          <button class="ikincil" onclick={() => durum.simNormalize()}>{t('sim.tamamla')}</button>
        {/if}
        <button class="ikincil alt-paylas" onclick={() => paylas('alt')}>{t('paylas')}</button>
      </div>
    </div>
  {/if}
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
    grid-template-columns: minmax(0, 1fr);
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

  .sahne-sim {
    padding-top: 8px;
    border-top: 1px solid var(--cizgi);
  }

  .alt-serit {
    position: sticky;
    bottom: 0;
    z-index: 12;
    display: grid;
    gap: 8px;
    padding: 10px 16px calc(10px + env(safe-area-inset-bottom));
    background: color-mix(in srgb, var(--yuzey) 94%, transparent);
    backdrop-filter: blur(10px);
    border-top: 1px solid var(--cizgi);
    container: alt / inline-size;
  }

  /* Büyük metinde şerit ekranın yarısını kaplamasın: en büyük iki blok yeter */
  @container alt (max-width: 20em) {
    .alt-serit :global(.serit li:nth-child(n + 3)) {
      display: none;
    }
  }

  @media (prefers-reduced-motion: no-preference) {
    .alt-serit {
      animation: alt-giris 160ms ease-out;
    }
  }

  @keyframes alt-giris {
    from {
      transform: translateY(100%);
    }
  }

  /* Yalnız sonuç + Paylaş: düğme blok listesinin sağ altındaki boşluğa oturur, şerit alçak kalır */
  .alt-serit.ust-uste {
    grid-template-areas: 'tek';
  }

  .alt-serit.ust-uste > * {
    grid-area: tek;
  }

  .alt-serit.ust-uste .alt-arac {
    align-self: end;
    justify-self: end;
  }

  .alt-serit :global(.esik-not) {
    display: none;
  }

  .alt-arac {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .alt-toplam {
    font-size: var(--t-13);
    color: var(--uyari);
  }

  .alt-arac .ikincil {
    flex: none;
    height: 44px;
    padding: 0 14px;
    border: 1px solid var(--cizgi-guclu);
    border-radius: var(--r-m);
    background: var(--yuzey);
    font-size: var(--t-13);
    font-weight: 650;
  }

  .alt-paylas {
    margin-left: auto;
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
      grid-template-columns: minmax(0, 1fr);
      gap: 14px;
      background: var(--yuzey);
    }

    .secili-bolge :global(.detay) {
      border-top: 0;
      padding-top: 0;
    }
  }
</style>
