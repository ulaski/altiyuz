<script lang="ts">
  /**
   * Parti tablosu: oy, sandalye, %90 aralık çubuğu ve baraj olasılığı.
   * Simülasyon modunda projeksiyona göre sandalye farkı da gösterilir.
   * Her satır aynı künyeyi taşır; sıra sandalye ve oya göre, elle öne alma yok.
   */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { partininIttifaki } from '../../lib/gorunum'
  import { ceviri, t } from '../../lib/i18n.svelte'

  let { baslikli = true, sikisik = false }: { baslikli?: boolean; sikisik?: boolean } = $props()

  const karsilastir = $derived(durum.mod === 'simulasyon')

  const satirlar = $derived.by(() => {
    const oz = durum.aktif
    const m = durum.aktifMerkez
    const s = durum.aktifSandalye
    if (!m || !s) return []
    const proj = durum.projeksiyonSandalye
    return m.partiler
      .map((id, k) => {
        const po = oz?.partiler.find((p) => p.id === id)
        return {
          id,
          oy: m.yurticiPay[k],
          sandalye: s[id] ?? 0,
          alt: po?.sandalye.alt ?? NaN,
          ust: po?.sandalye.ust ?? NaN,
          pGecti: po?.pGecti ?? NaN,
          fark: proj ? (s[id] ?? 0) - (proj[id] ?? 0) : 0,
          ittifak: partininIttifaki(id, durum.aktifIttifaklar),
          kalan: partiHaritasi[id]?.taban.tur === 'kalan',
        }
      })
      .sort((a, b) => Number(a.kalan) - Number(b.kalan) || b.sandalye - a.sandalye || b.oy - a.oy)
  })

  const olcekUst = $derived(Math.max(100, ...satirlar.map((r) => (Number.isNaN(r.ust) ? r.sandalye : r.ust))))
  const x = (v: number) => `${(Math.min(v, olcekUst) / olcekUst) * 100}%`
</script>

<section class="partiler" class:sikisik aria-labelledby="partiler-baslik">
  {#if baslikli}
    <h2 id="partiler-baslik" class="bolum-baslik">{t('partiler.baslik')}</h2>
  {:else}
    <h2 id="partiler-baslik" class="gorunmez">{t('partiler.baslik')}</h2>
  {/if}
  <table>
    <thead>
      <tr>
        <th scope="col" class="sol">{t('partiler.parti')}</th>
        <th scope="col">{t('partiler.oy')}</th>
        <th scope="col">{t('partiler.sandalye')}</th>
        <th scope="col" class="aralik-baslik">{t('partiler.aralik')}</th>
        <th scope="col">{t('partiler.baraj')}</th>
      </tr>
    </thead>
    <tbody>
      {#each satirlar as r (r.id)}
        {@const p = partiHaritasi[r.id]}
        {@const alti = !r.kalan && r.pGecti < 0.5}
        <tr class:alti>
          <th scope="row" class="sol">
            <span class="ad" title={p?.ad}><i style:background={p?.renk}></i>{p?.kisa ?? r.id}</span>
            {#if !r.kalan}
              <span class="ittifak">{r.ittifak ? r.ittifak.ad.replace(/ İttifakı$/, '') : t('partiler.ittifaksiz')}</span>
            {/if}
          </th>
          <td>{ceviri.yuzdeEtiket(r.oy, 1)}</td>
          <td class="sandalye">
            <b>{r.sandalye}</b>
            {#if !Number.isNaN(r.alt) && !r.kalan}
              <span class="aralik-mobil">{Math.round(r.alt)}–{Math.round(r.ust)}</span>
            {/if}
            {#if karsilastir && r.fark !== 0}
              <span class="fark" class:arti={r.fark > 0}>{r.fark > 0 ? '+' : '−'}{Math.abs(r.fark)}</span>
            {/if}
          </td>
          <td class="aralik">
            {#if !Number.isNaN(r.alt) && !r.kalan}
              <span class="ray" aria-hidden="true">
                <span class="bant" style:left={x(r.alt)} style:width={`calc(${x(r.ust)} - ${x(r.alt)})`} style:background={p?.renk}></span>
                <span class="nokta" style:left={x(r.sandalye)} style:background={p?.renk}></span>
              </span>
              <span class="aralik-metin">{Math.round(r.alt)}–{Math.round(r.ust)}</span>
            {/if}
          </td>
          <td class="baraj">
            {#if r.kalan}
              –
            {:else if Number.isNaN(r.pGecti)}
              …
            {:else}
              {ceviri.yuzdeEtiket(r.pGecti)}
            {/if}
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
</section>

<style>
  .partiler {
    display: grid;
    gap: 8px;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    font-size: var(--t-15);
  }

  thead th {
    font-size: var(--t-12);
    font-weight: 600;
    color: var(--ikincil);
    text-align: right;
    padding: 4px 0 8px 8px;
    border-bottom: 1px solid var(--cizgi-guclu);
    white-space: nowrap;
  }

  .sol {
    text-align: left;
    padding-left: 0;
  }

  tbody th,
  td {
    border-bottom: 1px solid var(--cizgi);
    padding: 8px 0 8px 8px;
    vertical-align: middle;
  }

  tbody th {
    font-weight: 600;
    padding-left: 0;
  }

  .ad {
    display: flex;
    align-items: center;
    gap: 8px;
    white-space: nowrap;
  }

  .ad i {
    flex: none;
    width: 10px;
    height: 10px;
    border-radius: 3px;
  }

  .ittifak {
    display: block;
    font-size: var(--t-12);
    font-weight: 500;
    color: var(--ikincil);
    padding-left: 18px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 22ch;
  }

  td {
    text-align: right;
    color: var(--ikincil);
    white-space: nowrap;
  }

  .sandalye b {
    font-size: var(--t-20);
    font-weight: 750;
    color: var(--murekkep);
    letter-spacing: -0.01em;
  }

  .fark {
    display: block;
    font-size: var(--t-12);
    font-weight: 650;
    color: var(--ikincil);
  }

  .fark.arti {
    color: var(--murekkep);
  }

  .aralik {
    width: 34%;
  }

  .ray {
    position: relative;
    display: block;
    height: 12px;
    margin-left: auto;
    background: linear-gradient(var(--cizgi), var(--cizgi)) center / 100% 1px no-repeat;
  }

  .bant {
    position: absolute;
    top: 3px;
    height: 6px;
    border-radius: 3px;
    opacity: 0.35;
    transition:
      left 300ms var(--ease),
      width 300ms var(--ease);
  }

  .nokta {
    position: absolute;
    top: 1px;
    width: 4px;
    height: 10px;
    margin-left: -2px;
    border-radius: 2px;
    transition: left 300ms var(--ease);
  }

  .aralik-metin {
    display: block;
    font-size: var(--t-12);
    margin-top: 2px;
  }

  tr.alti .sandalye b {
    color: var(--soluk);
  }

  tr.alti .ad {
    color: var(--ikincil);
  }

  .sikisik .aralik,
  .sikisik .aralik-baslik {
    display: none;
  }

  .aralik-mobil {
    display: none;
    font-size: var(--t-12);
  }

  @media (max-width: 520px) {
    .aralik,
    .aralik-baslik {
      display: none;
    }

    .aralik-mobil {
      display: block;
    }

    .ittifak {
      max-width: 14ch;
    }
  }
</style>
