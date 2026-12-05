<script lang="ts">
  /** Harita + lejant + erişilebilir bölge seçici + seçili bölge ayrıntısı. */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { bolgeRenkleri, karistir } from '../../lib/gorunum'
  import { t } from '../../lib/i18n.svelte'
  import BolgeDetay from './BolgeDetay.svelte'
  import Harita from './Harita.svelte'

  let { baslikli = true, detayli = true }: { baslikli?: boolean; detayli?: boolean } = $props()

  let harita = $state<ReturnType<typeof Harita> | null>(null)

  const bolgeler = $derived(durum.veri?.bolgeler ?? [])
  const renk = $derived(bolgeRenkleri(durum.aktif, durum.aktifMerkez, bolgeler.length))

  /** Lejantta yalnızca en az bir bölgede önde olan partiler */
  const lejant = $derived.by(() => {
    const say = new Map<string, number>()
    for (const r of renk) if (r.parti) say.set(r.parti, (say.get(r.parti) ?? 0) + 1)
    return [...say.entries()].sort((a, b) => b[1] - a[1]).map(([id, n]) => ({ id, n }))
  })

  const sirali = $derived(
    bolgeler.map((b, i) => ({ i, ad: b.ad })).sort((a, b) => a.ad.localeCompare(b.ad, 'tr')),
  )
</script>

<section class="harita-bolumu" aria-labelledby="harita-baslik">
  {#if baslikli}
    <h2 id="harita-baslik" class="bolum-baslik">{t('harita.baslik')}</h2>
    <p class="bolum-aciklama">{t('harita.aciklama')}</p>
  {:else}
    <h2 id="harita-baslik" class="gorunmez">{t('harita.baslik')}</h2>
  {/if}

  {#if durum.topo}
    <Harita
      bind:this={harita}
      topo={durum.topo}
      bolgeIdleri={bolgeler.map((b) => b.id)}
      bolgeAdlari={bolgeler.map((b) => b.ad)}
      renkler={renk.map((r) => r.renk)}
      secili={durum.secilenBolge}
      onsec={(i) => (durum.secilenBolge = i)}
    />
  {/if}

  <div class="alt">
    <ul class="lejant">
      {#each lejant as l (l.id)}
        {@const r = partiHaritasi[l.id]?.renk ?? '#999999'}
        <li>
          <span class="olcek" style:background={`linear-gradient(90deg, ${karistir(r, 0.28)}, ${r})`}></span>
          {partiHaritasi[l.id]?.kisa} <span class="n">{l.n}</span>
        </li>
      {/each}
    </ul>
    <label class="secici">
      <span class="gorunmez">{t('harita.sec')}</span>
      <select
        value={durum.secilenBolge ?? ''}
        onchange={(e) => {
          const v = (e.currentTarget as HTMLSelectElement).value
          durum.secilenBolge = v === '' ? null : Number(v)
          if (v === '') harita?.sifirla()
          else harita?.odakla(Number(v))
        }}
      >
        <option value="">{t('harita.secPlaceholder')}</option>
        {#each sirali as b (b.i)}
          <option value={b.i}>{b.ad}</option>
        {/each}
      </select>
    </label>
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

  .alt {
    display: flex;
    flex-wrap: wrap;
    gap: 10px 16px;
    align-items: center;
    justify-content: space-between;
  }

  .lejant {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 6px 14px;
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
    color: var(--soluk);
    font-weight: 500;
  }

  .secici select {
    height: 44px;
    min-width: 220px;
    max-width: 100%;
    padding: 0 36px 0 12px;
    border: 1px solid var(--cizgi-guclu);
    border-radius: var(--r-m);
    background: var(--yuzey)
      url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='12' height='8' viewBox='0 0 12 8'%3E%3Cpath d='M1 1l5 5 5-5' fill='none' stroke='%23575c66' stroke-width='1.6'/%3E%3C/svg%3E")
      no-repeat right 12px center;
    appearance: none;
    font-size: var(--t-15);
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
