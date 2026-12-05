<script lang="ts">
  /** Seçili seçim bölgesinin ayrıntısı: parti başına beklenen sandalye, birincilik ihtimali, tahmini oy. */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import PartiAdi from './PartiAdi.svelte'

  let { i, kisa = false, baslikli = true }: { i: number; kisa?: boolean; baslikli?: boolean } = $props()

  const bolge = $derived(durum.veri!.bolgeler[i])

  const satirlar = $derived.by(() => {
    const oz = durum.aktif
    const m = durum.aktifMerkez
    const temsili = durum.aktifBolgeSandalye
    if (!m) return []
    const Kt = temsili?.partiler.length ?? 0
    const K = m.partiler.length
    return m.partiler
      .map((id, k) => {
        const kk = oz ? oz.mc.partiler.indexOf(id) : -1
        const Km = oz ? oz.mc.partiler.length : 0
        const kt = temsili ? temsili.partiler.indexOf(id) : -1
        return {
          id,
          pay: m.bolgePay[i * K + k],
          // Meclis grafiğindeki temsilî simülasyonun bu bölgedeki sandalyesi
          vekil: kt >= 0 ? temsili!.v[i * Kt + kt] : 0,
          beklenen: oz && kk >= 0 ? oz.mc.bolgeOrtSandalye[i * Km + kk] : m.bolgeSandalye[i * K + k],
          birinci: oz && kk >= 0 ? oz.mc.bolgeBirincilik[i * Km + kk] : NaN,
        }
      })
      .filter((s) => s.vekil > 0 || s.beklenen >= 0.05 || s.pay >= 0.03)
      .sort((a, b) => b.vekil - a.vekil || b.beklenen - a.beklenen || b.pay - a.pay)
  })
</script>

<div class="detay">
  {#if baslikli}
  <div class="ust">
    <div>
      <h3>{bolge.ad}</h3>
      <p>{t('bolge.sandalye', { s: bolge.sandalye })}</p>
    </div>
  </div>
  {/if}
  <table>
    <thead>
      <tr>
        <th scope="col"><span class="gorunmez">{t('partiler.parti')}</span></th>
        <th scope="col">{t('bolge.oy')}</th>
        <th scope="col">{t('bolge.vekil')}</th>
        <th scope="col">{t('bolge.birincilik')}</th>
      </tr>
    </thead>
    <tbody>
      {#each satirlar as s (s.id)}
        <tr>
          <th scope="row"
            ><i style:background={partiHaritasi[s.id]?.renk}></i><PartiAdi id={s.id} {kisa} /></th
          >
          <td>{ceviri.yuzdeEtiket(s.pay, 1)}</td>
          <td class="guclu">
            {s.vekil}
            <small>{t('bolge.ortalama', { s: ceviri.sayi(s.beklenen, 1) })}</small>
          </td>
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
    line-height: 1.15;
  }

  td small {
    display: block;
    font-size: var(--t-12);
    font-weight: 400;
    color: var(--ikincil);
  }
</style>
