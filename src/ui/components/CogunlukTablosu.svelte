<script lang="ts">
  /** Bloklar için 301 / 360 / 400 olasılıkları ve sandalye aralığı. */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { ittifakGoster, partiKisa } from '../../lib/gorunum'

  let { baslikli = true }: { baslikli?: boolean } = $props()

  const oz = $derived(durum.aktif)
  const bloklar = $derived(
    oz ? oz.bloklar.filter((b) => b.sandalye.ust > 0 && (b.partiler.length > 1 || b.olasilik[301] >= 0.01)) : [],
  )
  const esikler = [301, 360, 400] as const
  /** Simülasyonda aynı bloğun projeksiyondaki 301 ihtimaline göre fark (yüzde puan) */
  function fark(id: string, p: number): number | null {
    if (durum.mod !== 'simulasyon' || !durum.projeksiyon) return null
    const b = durum.projeksiyon.bloklar.find((x) => x.id === id)
    if (!b) return null
    const d = Math.round((p - b.olasilik[301]) * 100)
    return d === 0 ? null : d
  }
  /** Şerit ve meclis grafiğiyle aynı temsilî turdaki blok toplamı */
  function gosterilen(partiler: string[], yedek: number): number {
    const s = durum.aktifSandalye
    return s ? partiler.reduce((t, p) => t + (s[p] ?? 0), 0) : Math.round(yedek)
  }
  const blokAdi = (b: { id: string; ad: string; partiler: string[] }) =>
    b.partiler.length === 1 && b.id === b.partiler[0] ? partiKisa(b.id) : ittifakGoster(b.ad)
</script>

<section class="cogunluk" class:soluk={durum.bayat} aria-labelledby="cogunluk-baslik">
  {#if baslikli}
    <h2 id="cogunluk-baslik" class="bolum-baslik">{t('cogunluk.baslik')}</h2>
  {:else}
    <h2 id="cogunluk-baslik" class="gorunmez">{t('cogunluk.baslik')}</h2>
  {/if}
  <table>
    <thead>
      <tr>
        <th scope="col" class="sol"><span class="gorunmez">{t('sim.ittifaklar')}</span></th>
        {#each esikler as e (e)}
          <th scope="col">
            <b>{e}+</b>
            <span>{t(`cogunluk.${e}`)}</span>
          </th>
        {/each}
      </tr>
    </thead>
    <tbody>
      {#each bloklar as b (b.id)}
        <tr>
          <th scope="row" class="sol">
            <span class="ad">
              <span class="renkler" aria-hidden="true">
                {#each b.partiler as p (p)}<i style:background={partiHaritasi[p]?.renk}></i>{/each}
              </span>
              {blokAdi(b)}
            </span>
            <span class="alt">
              {t('cogunluk.medyan', { s: gosterilen(b.partiler, b.sandalye.medyan) })}
              <span class="aralik">· {t('cogunluk.aralik', { alt: Math.round(b.sandalye.alt), ust: Math.round(b.sandalye.ust) })}</span>
            </span>
          </th>
          {#each esikler as e (e)}
            {@const p = b.olasilik[e]}
            <td class:guclu={e === 301}>
              <span class="deger">{ceviri.yuzdeEtiket(p)}</span>
              {#if e === 301}
                {@const d = fark(b.id, p)}
                {#if d !== null}
                  <span class="fark">{d > 0 ? '+' : '−'}{Math.abs(d)} {ceviri.dil === 'tr' ? 'puan' : 'pts'}</span>
                {/if}
              {/if}
            </td>
          {/each}
        </tr>
      {/each}
      {#if oz}
        <tr class="kimse">
          <th scope="row" class="sol" colspan="1">{t('ozet.cogunlukYok')}</th>
          <td class="guclu"><span class="deger">{ceviri.yuzdeEtiket(oz.pKimse)}</span></td>
          <td></td>
          <td></td>
        </tr>
      {/if}
    </tbody>
  </table>
</section>

<style>
  .cogunluk {
    display: grid;
    gap: 8px;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    font-size: var(--t-15);
  }

  thead th {
    text-align: right;
    vertical-align: bottom;
    padding: 0 0 8px 8px;
    border-bottom: 1px solid var(--cizgi-guclu);
    width: 18%;
  }

  thead th b {
    display: block;
    font-size: var(--t-15);
    font-weight: 750;
  }

  thead th span {
    display: block;
    font-size: var(--t-12);
    font-weight: 500;
    color: var(--ikincil);
    line-height: 1.25;
  }

  .sol {
    text-align: left;
    padding-left: 0;
    width: auto;
  }

  tbody th,
  td {
    border-bottom: 1px solid var(--cizgi);
    padding: 10px 0 10px 8px;
  }

  tbody th {
    padding-left: 0;
    font-weight: 650;
  }

  .ad {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .renkler {
    display: flex;
    gap: 2px;
    flex: none;
  }

  .renkler i {
    width: 6px;
    height: 14px;
    border-radius: 2px;
  }

  .alt {
    display: block;
    font-size: var(--t-12);
    font-weight: 500;
    color: var(--ikincil);
    margin-top: 2px;
  }

  @media (max-width: 520px) {
    .aralik {
      display: none;
    }

    thead th {
      width: 17%;
    }
  }

  td {
    text-align: right;
    position: relative;
    color: var(--ikincil);
  }

  td.guclu .deger {
    color: var(--murekkep);
    font-weight: 750;
    font-size: var(--t-20);
  }

  .fark {
    display: block;
    font-size: var(--t-12);
    font-weight: 600;
    color: var(--ikincil);
    white-space: nowrap;
  }

  .cogunluk {
    transition: opacity 250ms var(--ease);
  }

  .cogunluk.soluk {
    opacity: 0.6;
  }

  .kimse th {
    font-weight: 500;
    color: var(--ikincil);
  }

  .kimse td.guclu .deger {
    font-size: var(--t-17);
  }
</style>
