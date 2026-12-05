<script lang="ts">
  // GEÇİCİ test düzeneği: Monte Carlo worker'ının tarayıcıda çalıştığını doğrular.
  // Asıl arayüz Faz 5'te impeccable ile tasarlanacak.
  import { onDestroy } from 'svelte'
  import type { MCSonucu } from './engine/montecarlo'
  import { blokOzeti, partiOzetleri } from './engine/ozet'
  import { MCIstemci } from './lib/montecarloIstemci'
  import { varsayilanSenaryo } from './lib/varsayilanSenaryo'

  const istemci = new MCIstemci()
  let sonuc = $state<MCSonucu | null>(null)
  let ilerleme = $state(0)
  let sure = $state(0)
  let hata = $state('')

  const ozet = $derived(sonuc ? partiOzetleri(sonuc) : [])
  const cumhur = $derived(sonuc ? blokOzeti(sonuc, ['akp', 'mhp', 'yrp', 'bbp']) : null)

  async function calistir() {
    const t0 = performance.now()
    try {
      sonuc = await istemci.calistir(varsayilanSenaryo(), { tur: 5000 }, (o) => (ilerleme = o))
      sure = performance.now() - t0
    } catch (e) {
      hata = String(e)
    }
  }
  calistir()
  onDestroy(() => istemci.kapat())
</script>

<main>
  <h1>Altıyüz</h1>
  <p>Monte Carlo test düzeneği — yapım aşamasında.</p>
  {#if hata}
    <p data-testid="hata">{hata}</p>
  {:else if !sonuc}
    <p>Hesaplanıyor… %{Math.round(ilerleme * 100)}</p>
  {:else}
    <p data-testid="sure">{sonuc.tur} tur, {sure.toFixed(0)} ms</p>
    <table data-testid="sonuc">
      <thead><tr><th>Parti</th><th>Medyan</th><th>%5–95</th><th>P(baraj)</th></tr></thead>
      <tbody>
        {#each ozet as o (o.id)}
          <tr>
            <td>{o.id}</td>
            <td>{o.sandalye.medyan}</td>
            <td>{o.sandalye.alt.toFixed(0)}–{o.sandalye.ust.toFixed(0)}</td>
            <td>{o.pGecti.toFixed(2)}</td>
          </tr>
        {/each}
      </tbody>
    </table>
    {#if cumhur}
      <p data-testid="cumhur">Cumhur: medyan {cumhur.sandalye.medyan}, P(≥301) = {cumhur.olasilik[301].toFixed(2)}</p>
    {/if}
  {/if}
</main>
