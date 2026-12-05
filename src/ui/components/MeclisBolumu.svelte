<script lang="ts">
  /** Meclis grafiği + blok toplamları. Simülasyonda projeksiyonla yan yana karşılaştırma seçeneği. */
  import { durum } from '../../lib/durum.svelte'
  import { meclisDilimleri } from '../../lib/gorunum'
  import { t } from '../../lib/i18n.svelte'
  import Meclis from './Meclis.svelte'

  let { baslikli = true }: { baslikli?: boolean } = $props()

  const dilimler = $derived(durum.aktifSandalye ? meclisDilimleri(durum.aktifSandalye, durum.aktifIttifaklar) : [])

  const bloklar = $derived.by(() => {
    const s = durum.aktifSandalye
    if (!s) return []
    const dolu = durum.aktifIttifaklar.filter((i) => i.partiler.length)
    const ittifakli = new Set(dolu.flatMap((i) => i.partiler))
    return [
      ...dolu.map((i) => ({ id: i.id, ad: i.ad, s: i.partiler.reduce((a, p) => a + (s[p] ?? 0), 0) })),
      ...Object.entries(s)
        .filter(([p, v]) => !ittifakli.has(p) && v > 0)
        .map(([p, v]) => ({ id: p, ad: dilimler.find((d) => d.id === p)?.kisa ?? p, s: v })),
    ]
      .filter((b) => b.s > 0)
      .sort((a, b) => b.s - a.s)
  })
</script>

<section class="meclis-bolumu" aria-labelledby="meclis-baslik">
  {#if baslikli}
    <h2 id="meclis-baslik" class="bolum-baslik">{t('meclis.baslik')}</h2>
  {:else}
    <h2 id="meclis-baslik" class="gorunmez">{t('meclis.baslik')}</h2>
  {/if}
  <Meclis {dilimler} />
  <ul class="bloklar">
    {#each bloklar as b (b.id)}
      <li class:cogunluk={b.s >= 301}><span>{b.ad}</span><b>{b.s}</b></li>
    {/each}
  </ul>
  <p class="bolum-aciklama">{t('meclis.aciklama')}</p>
</section>

<style>
  .meclis-bolumu {
    display: grid;
    gap: 8px;
  }

  .bloklar {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 4px 16px;
    justify-content: center;
    font-size: var(--t-13);
  }

  .bloklar li {
    display: flex;
    gap: 6px;
    align-items: baseline;
    color: var(--ikincil);
  }

  .bloklar b {
    font-size: var(--t-17);
    color: var(--murekkep);
    font-weight: 750;
  }

  .bloklar li.cogunluk b {
    text-decoration: underline;
    text-decoration-thickness: 2px;
    text-underline-offset: 4px;
  }
</style>
