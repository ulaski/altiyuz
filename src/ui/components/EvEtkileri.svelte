<script lang="ts">
  /**
   * Şirket ev etkileri: her şirketin bir partiyi, tüm şirketlerin ağırlıklı ortalamasına göre sistematik olarak
   * ne kadar yüksek (+) ya da düşük (−) ölçtüğü. Ortalama hesaplanırken anketler bu farka göre düzeltilir.
   */
  import { acilinca } from '../../lib/analitik'
  import { durum } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { partiKisa } from '../../lib/gorunum'

  const a = $derived(durum.anketler)

  const sutunlar = $derived(
    a
      ? Object.entries(a.partiler)
          .filter(([id]) => id !== 'diger')
          .sort((p, q) => q[1].ort - p[1].ort)
          .slice(0, 5)
          .map(([id]) => id)
      : [],
  )

  const sirketler = $derived(
    a
      ? Object.entries(a.sirketler)
          .map(([id, s]) => ({ id, ...s }))
          .sort((p, q) => q.anket - p.anket || q.puan - p.puan || p.ad.localeCompare(q.ad, 'tr'))
      : [],
  )

  const isaretli = (v: number) => {
    const s = ceviri.sayi(Math.abs(v), 1)
    if (Math.abs(v) < 0.05) return ceviri.sayi(0, 1)
    return (v > 0 ? '+' : '−') + s
  }
</script>

{#if a && sirketler.length}
  <details class="ev">
    <summary onclick={acilinca('ayrinti', { bolum: 'ev-etkileri' })}>
      <h2 class="bolum-baslik">{t('ev.baslik')}</h2>
      <span class="ozet">{t('ev.ozet', { n: sirketler.length })}</span>
    </summary>
    <p class="bolum-aciklama">{t('ev.aciklama')}</p>
    <div class="kaydir">
      <table>
        <thead>
          <tr>
            <th scope="col" class="sirket">{t('son.sirket')}</th>
            <th scope="col">{t('ev.anket')}</th>
            <th scope="col">{t('ev.agirlik')}</th>
            {#each sutunlar as p (p)}
              <th scope="col">{partiKisa(p)}</th>
            {/each}
          </tr>
        </thead>
        <tbody>
          {#each sirketler as s (s.id)}
            <tr>
              <th scope="row" class="sirket">{s.ad}</th>
              <td>{s.anket}</td>
              <td class:puansiz={!s.puanli}>{ceviri.sayi(s.puan, 2)}{#if !s.puanli}<sup>*</sup>{/if}</td>
              {#each sutunlar as p (p)}
                {@const v = s.ev[p] ?? 0}
                <td class:guclu={Math.abs(v) >= 2} class:zayif={Math.abs(v) < 0.5}>{isaretli(v)}</td>
              {/each}
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
    <p class="not"><sup>*</sup> {t('ev.puansiz')}</p>
  </details>
{/if}

<style>
  .ev {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 6px;
  }

  summary {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 12px;
    min-height: 44px;
    cursor: pointer;
    list-style: none;
  }

  summary::-webkit-details-marker {
    display: none;
  }

  summary::after {
    content: '';
    flex: none;
    align-self: center;
    width: 8px;
    height: 8px;
    border-right: 1.5px solid var(--ikincil);
    border-bottom: 1.5px solid var(--ikincil);
    transform: rotate(45deg) translateY(-2px);
    transition: transform 160ms var(--ease);
  }

  details[open] summary::after {
    transform: rotate(225deg) translate(-2px, 0);
  }

  summary h2 {
    margin: 0;
  }

  .ozet {
    margin-left: auto;
    font-size: var(--t-13);
    color: var(--ikincil);
  }

  .kaydir {
    overflow-x: auto;
    margin-top: 6px;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    font-size: var(--t-13);
    font-variant-numeric: tabular-nums;
  }

  thead th {
    font-size: var(--t-12);
    font-weight: 600;
    color: var(--ikincil);
    text-align: right;
    padding: 4px 0 6px 6px;
    border-bottom: 1px solid var(--cizgi-guclu);
    white-space: nowrap;
  }


  th.sirket {
    position: sticky;
    left: 0;
    text-align: left;
    padding-left: 0;
    background: var(--zemin);
  }

  tbody th {
    font-weight: 600;
    padding: 6px 8px 6px 0;
    max-width: 7.5em;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }

  tbody th,
  td {
    height: 34px;
    border-bottom: 1px solid var(--cizgi);
  }

  td {
    text-align: right;
    padding-left: 6px;
    color: var(--murekkep);
    white-space: nowrap;
  }

  td.zayif,
  td.puansiz {
    color: var(--ikincil);
  }

  td.guclu {
    font-weight: 700;
  }

  sup {
    font-size: 0.75em;
    line-height: 0;
  }

  .not {
    font-size: var(--t-12);
    color: var(--ikincil);
  }
</style>
