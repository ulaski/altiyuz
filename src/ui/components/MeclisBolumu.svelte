<script lang="ts">
  /** Meclis grafiği + parti lejantı (blok toplamları SonucSeridi'nde). */
  import { durum } from '../../lib/durum.svelte'
  import { koltukBolgeleri, meclisDilimleri } from '../../lib/gorunum'
  import { t } from '../../lib/i18n.svelte'
  import Meclis from './Meclis.svelte'
  import PartiAdi from './PartiAdi.svelte'

  let { baslikli = true }: { baslikli?: boolean } = $props()

  const dilimler = $derived(durum.aktifSandalye ? meclisDilimleri(durum.aktifSandalye, durum.aktifIttifaklar) : [])

  /** Parti lejantı: tipik simülasyondaki sandalyeler, meclisteki sırayla */
  const bolgeler = $derived(koltukBolgeleri(dilimler, durum.aktifBolgeSandalye))
  const bolgeAdi = (i: number) => durum.veri?.bolgeler[i]?.ad ?? ''

  const lejant = $derived(dilimler.filter((d) => d.sandalye > 0))
</script>

<section class="meclis-bolumu" aria-labelledby="meclis-baslik">
  {#if baslikli}
    <h2 id="meclis-baslik" class="bolum-baslik">{t('meclis.baslik')}</h2>
  {:else}
    <h2 id="meclis-baslik" class="gorunmez">{t('meclis.baslik')}</h2>
  {/if}
  <Meclis {dilimler} {bolgeler} {bolgeAdi} onvurgu={(i) => (durum.vurguBolge = i)} />
  <ul class="lejant" aria-label={t('meclis.partiler')}>
    {#each lejant as d (d.id)}
      <li><i style:background={d.renk}></i><PartiAdi id={d.id} kisa /><b>{d.sandalye}</b></li>
    {/each}
  </ul>
  <p class="bolum-aciklama">{t('meclis.aciklama')}</p>
</section>

<style>
  .meclis-bolumu {
    display: grid;
    gap: 8px;
  }

  .lejant {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 4px 14px;
    justify-content: center;
    font-size: var(--t-13);
    font-weight: 600;
  }

  .lejant li {
    display: flex;
    gap: 6px;
    align-items: center;
  }

  .lejant i {
    width: 10px;
    height: 10px;
    border-radius: 50%;
  }

  .lejant b {
    font-weight: 750;
    color: var(--ikincil);
  }
</style>
