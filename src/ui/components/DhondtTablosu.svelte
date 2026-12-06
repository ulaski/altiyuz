<script lang="ts">
  /**
   * Seçili bölgenin D'Hondt hesabı: bölge oyları (bütün simülasyonların ortancası, bkz. durum.aktifOylar)
   * 1, 2, 3… ile bölünür, en büyük S bölüm sandalye kazanır. Son sandalye, sıradaki bölüm ve her partinin bir
   * sandalye daha için gereken oyu. Meclis grafiği uzlaşı meclisini gösterir (tek bir tur değil); bu oyların
   * D'Hondt'u oradaki dağılımdan farklıysa, kıl payı bölgelerde olur, bunu açıkça söyler. Böyle bölgelerde kapalı
   * başlıkta kıl payı cümlesi yerine "son sandalye başa baş" yazar; kıl payı bu oyların D'Hondt'una göredir ve
   * meclis grafiğiyle çelişir (ör. grafikte sandalyesi olan partiye "bir sandalye kazanır" demek).
   */
  import { acilinca } from '../../lib/analitik'
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { dhondtAnaliz } from '../../lib/dhondtAnaliz'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import PartiAdi from './PartiAdi.svelte'

  let { i }: { i: number } = $props()

  const S = $derived(durum.veri!.bolgeler[i].sandalye)

  const analiz = $derived.by(() => {
    const o = durum.aktifOylar
    if (!o) return null
    const K = o.partiler.length
    const oy = o.bolgeOy.subarray(i * K, (i + 1) * K)
    const a = dhondtAnaliz(oy, o.gecti, S)
    let toplam = 0
    for (let k = 0; k < K; k++) toplam += oy[k]
    const kalan = (k: number) => partiHaritasi[o.partiler[k]]?.taban.tur === 'kalan'
    const satirlar = a.satirlar
      .filter((s) => !kalan(s.k) && (s.gecti || s.oy / toplam >= 0.01))
      .sort((x, y) => Number(y.gecti) - Number(x.gecti) || y.oy - x.oy)
    const enCok = Math.max(0, ...satirlar.map((s) => s.sandalye))
    // Meclis grafiğindeki (uzlaşı) dağılımla karşılaştır
    const g = durum.aktifBolgeSandalye
    const goster = (k: number) => {
      const kg = g ? g.partiler.indexOf(o.partiler[k]) : -1
      return kg >= 0 ? g!.v[i * g!.partiler.length + kg] : 0
    }
    const farkli = a.satirlar.filter((s) => s.sandalye !== goster(s.k)).sort((x, y) => y.oy - x.oy)
    const kayan = farkli.reduce((t, s) => t + Math.max(0, s.sandalye - goster(s.k)), 0)
    return { o, a, satirlar, sutun: Math.min(S, enCok + 1), farkli, goster, kayan }
  })

  const ad = (k: number) => {
    const id = analiz!.o.partiler[k]
    return partiHaritasi[id]?.kisa ?? id
  }
</script>

{#if analiz && analiz.satirlar.length}
  {@const { a, satirlar, sutun } = analiz}
  <details class="dhondt">
    <summary onclick={acilinca('ayrinti', { bolum: 'dhondt' })}>
      <h4>{t('dhondt.baslik')}</h4>
      {#if analiz.farkli.length}
        <span class="ozet">
          {t(analiz.kayan > 1 ? 'dhondt.basabasCok' : 'dhondt.basabas', {
            n: analiz.kayan,
            p: ceviri.liste(analiz.farkli.map((s) => ad(s.k))),
          })}
        </span>
      {:else if a.kilPayi}
        <span class="ozet">
          {t('dhondt.kilPayi', { p: ad(a.kilPayi.k), o: ceviri.sayi(a.kilPayi.gereken), k: ad(a.kilPayi.kimden) })}
        </span>
      {/if}
    </summary>
    <p class="aciklama">{t('dhondt.aciklama', { s: S })}</p>
    {#if analiz.farkli.length}
      <p class="aciklama uyari">
        {t(analiz.kayan > 1 ? 'dhondt.farkliCok' : 'dhondt.farkli', {
          n: analiz.kayan,
          h: analiz.farkli.map((s) => `${ad(s.k)} ${s.sandalye}`).join(', '),
          m: analiz.farkli.map((s) => `${ad(s.k)} ${analiz.goster(s.k)}`).join(', '),
        })}
      </p>
    {/if}
    {#if a.son && a.siradaki}
      <p class="aciklama">
        {t('dhondt.son', {
          p: ad(a.son.k),
          b: ceviri.sayi(a.son.bolum),
          r: ad(a.siradaki.k),
          q: ceviri.sayi(a.siradaki.bolum),
        })}
      </p>
    {/if}
    <div class="kaydir">
      <table>
        <thead>
          <tr>
            <th scope="col" class="parti"><span class="gorunmez">{t('partiler.parti')}</span></th>
            <th scope="col">{t('dhondt.oy')}</th>
            {#each { length: sutun } as _, d (d)}
              <th scope="col">÷{d + 1}</th>
            {/each}
            <th scope="col" class="gereken">{t('dhondt.gereken')}</th>
          </tr>
        </thead>
        <tbody>
          {#each satirlar as s (s.k)}
            <tr class:alti={!s.gecti}>
              <th scope="row" class="parti">
                <i style:background={partiHaritasi[analiz.o.partiler[s.k]]?.renk}></i><PartiAdi id={analiz.o.partiler[s.k]} kisa />
              </th>
              <td class="oy">{ceviri.oy(s.oy, true)}</td>
              {#each s.bolumler.slice(0, sutun) as q, d (d)}
                {@const kazandi = s.gecti && d < s.sandalye}
                {@const son = kazandi && a.son?.k === s.k && d === s.sandalye - 1}
                {@const sira = !kazandi && a.siradaki?.k === s.k && d === s.sandalye}
                <td class:kazandi class:son class:sira>{s.gecti ? ceviri.oy(q, true) : ''}</td>
              {/each}
              <td class="gereken">
                {#if !s.gecti}
                  {t('dhondt.barajAlti')}
                {:else if !Number.isNaN(s.gereken)}
                  +{ceviri.sayi(s.gereken)}
                {/if}
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  </details>
{/if}

<style>
  .dhondt {
    min-width: 0;
    margin-top: 14px;
    border-top: 1px solid var(--cizgi);
  }

  summary {
    display: grid;
    grid-template-columns: 1fr auto;
    column-gap: 12px;
    align-items: center;
    min-height: 44px;
    padding: 8px 0;
    cursor: pointer;
    list-style: none;
  }

  summary::-webkit-details-marker {
    display: none;
  }

  summary::after {
    content: '';
    grid-column: 2;
    grid-row: 1;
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

  .uyari {
    padding-left: 10px;
    border-left: 2px solid var(--cizgi-guclu);
    color: var(--murekkep);
  }

  h4 {
    font-size: var(--t-15);
    font-weight: 700;
  }

  .ozet {
    grid-column: 1 / -1;
    font-size: var(--t-13);
    color: var(--ikincil);
  }

  .aciklama {
    font-size: var(--t-13);
    color: var(--ikincil);
    margin-bottom: 6px;
  }

  .kaydir {
    max-width: 100%;
    overflow-x: auto;
    margin-top: 4px;
  }

  table {
    border-collapse: collapse;
    font-size: var(--t-13);
    font-variant-numeric: tabular-nums;
    min-width: 100%;
  }

  thead th {
    font-size: var(--t-12);
    font-weight: 600;
    color: var(--ikincil);
    text-align: right;
    padding: 4px 0 6px 10px;
    border-bottom: 1px solid var(--cizgi-guclu);
    white-space: nowrap;
  }

  th.parti {
    position: sticky;
    left: 0;
    text-align: left;
    padding-left: 0;
    padding-right: 8px;
    background: var(--yuzey);
    white-space: nowrap;
    font-weight: 600;
  }

  tbody th i {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 3px;
    margin-right: 6px;
  }

  td,
  tbody th {
    height: 34px;
    border-bottom: 1px solid var(--cizgi);
  }

  td {
    text-align: right;
    padding-left: 10px;
    color: var(--ikincil);
    white-space: nowrap;
  }

  td.oy {
    color: var(--murekkep);
  }

  td.kazandi {
    color: var(--murekkep);
    font-weight: 700;
  }

  td.son,
  td.sira {
    text-decoration: underline;
    text-decoration-thickness: 1.5px;
    text-underline-offset: 4px;
  }

  td.sira {
    text-decoration-style: dashed;
  }

  .gereken {
    padding-left: 14px;
  }

  tr.alti th,
  tr.alti td {
    color: var(--ikincil);
    font-weight: 400;
  }
</style>
