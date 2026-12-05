<script lang="ts">
  /** Parti adı: kap genişse tam resmî ad, darsa kısaltma (bkz. app.css .ad-kabi). */
  import { partiAd, partiKisa } from '../../lib/gorunum'

  let { id, kisa = false }: { id: string; kisa?: boolean } = $props()
</script>

{#if kisa}
  <span title={partiAd(id)}>{partiKisa(id)}</span>
{:else}
  <span class="ad-tam">{partiAd(id)}</span><abbr class="ad-kisa" title={partiAd(id)}>{partiKisa(id)}</abbr>
{/if}

<style>
  abbr {
    text-decoration: none;
  }
</style>
