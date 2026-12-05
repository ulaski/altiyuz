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

  let { baslikli = true, detayli = true }: { baslikli?: boolean; detayli?: boolean } = $props()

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

<section class="harita-bolumu" aria-labelledby="harita-baslik" data-harita-alani>
  {#if baslikli}
    <h2 id="harita-baslik" class="bolum-baslik">{t('harita.baslik')}</h2>
    <p class="bolum-aciklama">{t('harita.aciklama')}</p>
  {:else}
    <h2 id="harita-baslik" class="gorunmez">{t('harita.baslik')}</h2>
  {/if}

  <div class="arac-satiri">
    <AramaKutusu {secenekler} secili={durum.secilenBolge} onsec={(i) => (durum.secilenBolge = i)} />
  </div>

  {#if durum.topo}
    <div class="bayat-hedef" class:bayat={durum.bayat}>
      <Harita
        topo={durum.topo}
        bolgeIdleri={bolgeler.map((b) => b.id)}
        bolgeAdlari={bolgeler.map((b) => b.ad)}
        renkler={renk.map((r) => r.renk)}
        secili={durum.secilenBolge}
        onsec={(i) => (durum.secilenBolge = i)}
      >
        {#snippet kart(i)}
          <BolgeKarti {i} />
        {/snippet}
      </Harita>
    </div>
  {/if}

  <div class="lejant-alani">
    <p class="lejant-aciklama">{t('harita.lejant')}</p>
    <ul class="lejant">
      {#each lejant as l (l.id)}
        {@const r = partiHaritasi[l.id]?.renk ?? '#999999'}
        <li>
          <span class="olcek" style:background={`linear-gradient(90deg, ${karistir(r, 0.28, tema.zemin)}, ${r})`}></span>
          <PartiAdi id={l.id} /> <span class="n">{t('harita.bolgeSayisi', { n: l.n })}</span>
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
