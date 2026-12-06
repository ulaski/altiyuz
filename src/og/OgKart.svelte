<script lang="ts">
  /**
   * Paylaşım önizleme kartı (og:image, 1200 × 630). `pipeline/scripts/og.mjs` sunucu tarafında çizer ve başsız
   * Chrome ile PNG'ye çevirir. Sayılar tahminin günlük kaydından (public/data/gecmis.json, en yeni kayıt,
   * varsayılan senaryo): sandalyesi olan partiler, sandalyeye göre, %90 aralığıyla; meclis grafiği sayfadakiyle
   * aynı bileşen. Arayüz tek mürekkep tonunda, renk yalnız partilerde.
   */
  import Meclis from '../ui/components/Meclis.svelte'
  import { meclisDilimleri, partiKisa } from '../lib/gorunum'
  import { partiHaritasi } from '../lib/partiler'
  import type { IttifakTanimi } from '../engine/tipler'

  interface Parti {
    id: string
    s: number
    alt: number
    ust: number
  }

  let {
    partiler,
    ittifaklar,
    alan,
  }: {
    partiler: Parti[]
    /** Meclis grafiğinde partilerin sırası (ittifaklar yan yana) için */
    ittifaklar: IttifakTanimi[]
    alan: string
  } = $props()

  const dilimler = $derived(meclisDilimleri(Object.fromEntries(partiler.map((p) => [p.id, p.s])), ittifaklar))
  const gosterilen = $derived(partiler.filter((p) => p.s > 0).sort((a, b) => b.s - a.s))
</script>

<div class="kart">
  <header>
    <div class="marka">
      <svg viewBox="0 0 28 16" width="56" height="32" aria-hidden="true">
        <path d="M2 15a12 12 0 0 1 24 0" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" />
        <path d="M8 15a6 6 0 0 1 12 0" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" opacity=".45" />
      </svg>
      <span>Altıyüz</span>
    </div>
    <p class="alt-baslik">TBMM sandalye projeksiyonu</p>
    <span class="alan">{alan}</span>
  </header>

  <div class="govde">
    <ul class="partiler">
      {#each gosterilen as p (p.id)}
        <li>
          <span class="renk" style:background={partiHaritasi[p.id]?.renk}></span>
          <span class="ad">{partiKisa(p.id)}</span>
          <b>{p.s}</b>
          <span class="aralik">{p.alt}–{p.ust}</span>
        </li>
      {/each}
    </ul>
    <div class="meclis">
      <Meclis {dilimler} />
    </div>
  </div>
</div>

<style>
  .kart {
    width: 1200px;
    height: 630px;
    padding: 52px 64px 48px;
    display: grid;
    grid-template-rows: auto 1fr;
    gap: 24px;
    background: var(--zemin);
    color: var(--murekkep);
    overflow: hidden;
  }
  header {
    display: flex;
    align-items: baseline;
    gap: 20px;
  }
  .marka {
    display: flex;
    align-items: center;
    gap: 14px;
    font-size: 44px;
    font-weight: 800;
    letter-spacing: -0.02em;
  }
  .marka svg {
    align-self: center;
  }
  .alt-baslik {
    font-size: 26px;
    color: var(--ikincil);
    font-weight: 500;
  }
  .alan {
    margin-left: auto;
    font-size: 22px;
    font-weight: 700;
  }
  .govde {
    display: grid;
    grid-template-columns: auto 660px;
    justify-content: space-between;
    align-items: center;
    gap: 40px;
    min-height: 0;
  }
  /* Tek ızgara: sayılar ve aralıklar satırlar arasında hizalı */
  .partiler {
    list-style: none;
    margin: 0;
    padding: 0;
    display: grid;
    grid-template-columns: 16px auto auto auto;
    align-items: baseline;
    column-gap: 14px;
    row-gap: 3px;
    font-size: 24px;
    font-weight: 600;
    white-space: nowrap;
  }
  .partiler li {
    display: contents;
  }
  .renk {
    width: 16px;
    height: 16px;
    border-radius: 50%;
    align-self: center;
  }
  .partiler b {
    justify-self: end;
    padding-left: 12px;
    font-size: 30px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.01em;
  }
  .aralik {
    color: var(--soluk);
    font-size: 19px;
    font-weight: 500;
    font-variant-numeric: tabular-nums;
  }
  .meclis {
    width: 660px;
  }
  /* Meclis bileşeni sayfada en çok 520 px; kartta alanın tamamı */
  .meclis :global(figure),
  .meclis :global(.meclis) {
    max-width: none;
  }
  .meclis :global(svg) {
    width: 100%;
    height: auto;
  }
</style>
