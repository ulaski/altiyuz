<script lang="ts">
  /** Harita + lejant + bölge arama kutusu + seçili bölgenin mini kartı ve ayrıntı tablosu. */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { bolgeRenkleri, karistir } from '../../lib/gorunum'
  import PartiAdi from './PartiAdi.svelte'
  import { t } from '../../lib/i18n.svelte'
  import { tema } from '../../lib/tema.svelte'
  import AramaKutusu from './AramaKutusu.svelte'
  import BolgeDetay from './BolgeDetay.svelte'
  import BolgeKarti from './BolgeKarti.svelte'
  import Harita from './Harita.svelte'

  let {
    baslikli = true,
    detayli = true,
    doldur = false,
    kartHaritada = $bindable(true),
  }: {
    baslikli?: boolean
    detayli?: boolean
    /** Sabit yükseklikli kapta: harita kalan yüksekliğe sığacak kadar büyür (en-boy 2:1) */
    doldur?: boolean
    /** Seçili bölgenin mini kartı haritanın üstünde mi (harita kısa kalınca kart dışarıda gösterilir) */
    kartHaritada?: boolean
  } = $props()

  let yerG = $state(0)
  let yerY = $state(0)
  const haritaG = $derived(doldur && yerG && yerY ? Math.max(280, Math.min(yerG, yerY * 2)) : null)
  // Kart yaklaşık 230 piksel; haritanın yarısından fazlasını kapatacaksa haritanın üstüne koyma
  $effect(() => {
    kartHaritada = !doldur || (haritaG ?? 0) / 2 >= 400
  })

  const bolgeler = $derived(durum.veri?.bolgeler ?? [])
  const renk = $derived(bolgeRenkleri(durum.aktif, durum.aktifMerkez, bolgeler.length, tema.zemin))

  /** Lejantta yalnızca en az bir bölgede önde olan partiler */
  const lejant = $derived.by(() => {
    const say = new Map<string, number>()
    for (const r of renk) if (r.parti) say.set(r.parti, (say.get(r.parti) ?? 0) + 1)
    return [...say.entries()].sort((a, b) => b[1] - a[1]).map(([id, n]) => ({ id, n }))
  })

  const secenekler = $derived(bolgeler.map((b, i) => ({ i, ad: b.ad, ilAd: b.ilAd, sandalye: b.sandalye })))
</script>

{#snippet kartIcerik(i: number)}
  <BolgeKarti {i} />
{/snippet}

<section class="harita-bolumu" class:doldur aria-labelledby="harita-baslik" data-harita-alani>
  {#if baslikli}
    <h2 id="harita-baslik" class="bolum-baslik">{t('harita.baslik')}</h2>
    <p class="bolum-aciklama">{t('harita.aciklama')}</p>
  {:else}
    <h2 id="harita-baslik" class="gorunmez">{t('harita.baslik')}</h2>
  {/if}

  <div class="arac-satiri">
    <AramaKutusu {secenekler} secili={durum.secilenBolge} onsec={(i) => durum.bolgeSec(i, 'arama')} />
  </div>

  {#if durum.topo}
    <div class="harita-yer bayat-hedef" class:bayat={durum.bayat} bind:clientWidth={yerG} bind:clientHeight={yerY}>
      <div class="harita-kap" style:width={haritaG ? `${haritaG}px` : null}>
      <Harita
        yuzenKart={doldur}
        kart={kartHaritada ? kartIcerik : undefined}
        topo={durum.topo}
        bolgeIdleri={bolgeler.map((b) => b.id)}
        bolgeAdlari={bolgeler.map((b) => b.ad)}
        renkler={renk.map((r) => r.renk)}
        secili={durum.secilenBolge}
        isaretli={durum.vurguBolge}
        onsec={(i) => durum.bolgeSec(i, 'harita')}
      >
      </Harita>
      </div>
    </div>
  {/if}

  <div class="lejant-alani">
    <p class="lejant-aciklama">{t('harita.lejant')}</p>
    <ul class="lejant">
      {#each lejant as l (l.id)}
        {@const r = partiHaritasi[l.id]?.renk ?? '#999999'}
        <li>
          <span class="olcek" style:background={`linear-gradient(90deg, ${karistir(r, 0.28, tema.zemin)}, ${r})`}></span>
          <PartiAdi id={l.id} /> <span class="n">{t('harita.bolgeSayisi', { n: l.n, s: durum.aktifSandalye?.[l.id] ?? 0 })}</span>
        </li>
      {/each}
    </ul>
  </div>

  {#if detayli}
    {#if durum.secilenBolge !== null && durum.veri}
      <BolgeDetay i={durum.secilenBolge} />
    {:else}
      <p class="ipucu">{t('harita.ipucu')}</p>
    {/if}
  {/if}
  <p class="osm">{t('harita.osm')}</p>
</section>

<style>
  .harita-bolumu {
    display: grid;
    gap: 10px;
  }

  .arac-satiri {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }

  .doldur {
    display: flex;
    flex-direction: column;
    height: 100%;
    min-height: 0;
  }

  .doldur .harita-yer {
    flex: 1 1 0;
    min-height: 0;
    display: flex;
    align-items: center;
    justify-content: center;
  }

  .harita-kap {
    width: 100%;
  }

  /* Yatay telefon: harita (yaklaşık 1,7:1) arama kutusuyla birlikte tek ekrana sığsın */
  @media (orientation: landscape) and (max-height: 600px) {
    .harita-bolumu:not(.doldur) .harita-kap {
      max-width: calc((100dvh - var(--ust-y) - 72px) * 1.7);
      margin-inline: auto;
    }
  }

  .bayat-hedef {
    transition: opacity 250ms var(--ease);
  }

  .bayat-hedef.bayat {
    opacity: 0.6;
  }

  .lejant-alani {
    display: grid;
    gap: 6px;
  }

  .lejant-aciklama {
    font-size: var(--t-12);
    color: var(--ikincil);
  }

  .lejant {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 6px 16px;
    font-size: var(--t-13);
    font-weight: 600;
  }

  .lejant li {
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .olcek {
    width: 22px;
    height: 10px;
    border-radius: 3px;
  }

  .n {
    color: var(--ikincil);
    font-weight: 500;
  }

  .ipucu {
    font-size: var(--t-13);
    color: var(--ikincil);
  }

  .osm {
    font-size: var(--t-12);
    color: var(--soluk);
  }
</style>
