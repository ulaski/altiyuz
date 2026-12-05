<script lang="ts">
  /** Seçili seçim bölgesinin ayrıntısı: parti başına beklenen sandalye, birincilik ihtimali, tahmini oy. */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'

  let { i }: { i: number } = $props()

  const bolge = $derived(durum.veri!.bolgeler[i])

  const satirlar = $derived.by(() => {
    const oz = durum.aktif
    const m = durum.aktifMerkez
    if (!m) return []
    const K = m.partiler.length
    return m.partiler
      .map((id, k) => {
        const kk = oz ? oz.mc.partiler.indexOf(id) : -1
        const Km = oz ? oz.mc.partiler.length : 0
        return {
          id,
          pay: m.bolgePay[i * K + k],
          beklenen: oz && kk >= 0 ? oz.mc.bolgeOrtSandalye[i * Km + kk] : m.bolgeSandalye[i * K + k],
          birinci: oz && kk >= 0 ? oz.mc.bolgeBirincilik[i * Km + kk] : NaN,
        }
      })
      .filter((s) => s.beklenen >= 0.05 || s.pay >= 0.03)
      .sort((a, b) => b.beklenen - a.beklenen || b.pay - a.pay)
  })
</script>

<div class="detay">
  <div class="ust">
    <div>
      <h3>{bolge.ad}</h3>
      <p>{t('bolge.sandalye', { s: bolge.sandalye })}</p>
    </div>
    <button class="kapat" onclick={() => (durum.secilenBolge = null)} aria-label={t('bolge.kapat')}>
      <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"
        ><path d="M5 5l10 10M15 5L5 15" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" /></svg
      >
    </button>
  </div>
  <table>
    <thead>
      <tr>
        <th scope="col"><span class="gorunmez">{t('partiler.parti')}</span></th>
        <th scope="col">{t('bolge.oy')}</th>
        <th scope="col">{t('bolge.beklenen')}</th>
        <th scope="col">{t('bolge.birincilik')}</th>
      </tr>
    </thead>
    <tbody>
      {#each satirlar as s (s.id)}
        <tr>
          <th scope="row"
            ><i style:background={partiHaritasi[s.id]?.renk}></i>{partiHaritasi[s.id]?.kisa ?? s.id}</th
          >
          <td>{ceviri.yuzdeEtiket(s.pay, 1)}</td>
          <td class="guclu">{ceviri.sayi(s.beklenen, 1)}</td>
          <td>{Number.isNaN(s.birinci) ? '–' : ceviri.yuzdeEtiket(s.birinci)}</td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<style>
  .detay {
    border-top: 1px solid var(--cizgi);
    padding-top: 12px;
  }

  .ust {
    display: flex;
    justify-content: space-between;
    align-items: start;
    gap: 12px;
  }

  h3 {
    font-size: var(--t-20);
    font-weight: 750;
    letter-spacing: -0.01em;
  }

  .ust p {
    color: var(--ikincil);
    font-size: var(--t-13);
  }

  .kapat {
    width: 44px;
    height: 44px;
    margin: -8px -8px 0 0;
    display: grid;
    place-items: center;
    border: 0;
    background: none;
    border-radius: var(--r-m);
    color: var(--ikincil);
  }

  .kapat:hover {
    background: var(--yuzey-2);
    color: var(--murekkep);
  }

  table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 8px;
    font-size: var(--t-15);
  }

  thead th {
    font-size: var(--t-12);
    font-weight: 600;
    color: var(--ikincil);
    text-align: right;
    padding: 4px 0 6px;
    border-bottom: 1px solid var(--cizgi-guclu);
  }

  tbody th {
    text-align: left;
    font-weight: 600;
    white-space: nowrap;
  }

  tbody th i {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 3px;
    margin-right: 8px;
  }

  td,
  tbody th {
    height: 38px;
    border-bottom: 1px solid var(--cizgi);
  }

  td {
    text-align: right;
    color: var(--ikincil);
  }

  td.guclu {
    color: var(--murekkep);
    font-weight: 700;
  }
</style>
