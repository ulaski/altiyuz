<script lang="ts">
  /**
   * Parti tablosu: oy, sandalye ve %90 aralık çubuğu. "Barajın altında" merkez senaryodan.
   * Simülasyon modunda projeksiyona göre sandalye farkı da gösterilir.
   * Her satır aynı künyeyi taşır; sıra sandalye ve oya göre, elle öne alma yok.
   */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { ittifakGoster, partininIttifaki } from '../../lib/gorunum'
  import PartiAdi from './PartiAdi.svelte'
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
          // Beklenen ülke geneli oy (yurt içi + yurt dışı), merkez senaryo
          oySayisi: m.toplamOy[k],
          // Kalın sayı meclis grafiğiyle aynı uzlaşı meclisinden (toplam 600); MC gelmeden önce merkez senaryo
          sandalye: s[id] ?? 0,
          alt: po?.sandalye.alt ?? NaN,
          ust: po?.sandalye.ust ?? NaN,
          // Merkez senaryoda parti (ya da ittifakı) barajın altında
          alti: !m.gecti[k] && partiHaritasi[id]?.taban.tur !== 'kalan',
          fark: 0,
          ittifak: partininIttifaki(id, durum.aktifIttifaklar),
          kalan: partiHaritasi[id]?.taban.tur === 'kalan',
        }
      })
      // Simülasyonda fark, projeksiyonun gösterilen sandalyelerine göre
      .map((r) => ({ ...r, fark: proj ? r.sandalye - (proj[r.id] ?? 0) : 0 }))
      .sort((a, b) => Number(a.kalan) - Number(b.kalan) || b.sandalye - a.sandalye || b.oy - a.oy)
  })

  const olcekUst = $derived(Math.max(100, ...satirlar.map((r) => (Number.isNaN(r.ust) ? r.sandalye : r.ust))))
  const x = (v: number) => `${(Math.min(v, olcekUst) / olcekUst) * 100}%`
</script>

<section class="partiler ad-kabi" class:sikisik class:soluk={durum.bayat} aria-labelledby="partiler-baslik">
  {#if baslikli}
    <h2 id="partiler-baslik" class="bolum-baslik">{t('partiler.baslik')}</h2>
  {:else}
    <h2 id="partiler-baslik" class="gorunmez">{t('partiler.baslik')}</h2>
  {/if}
  <!-- Çok büyük metinde tablo sayfayı değil kendi kutusunu yatay kaydırır -->
  <div class="kaydir">
    <table>
      <thead>
        <tr>
          <th scope="col" class="sol">{t('partiler.parti')}</th>
          <th scope="col">{t('partiler.oy')}</th>
          <th scope="col">{t('partiler.sandalye')}</th>
          <th scope="col" class="aralik-baslik">{t('partiler.aralik')}</th>
        </tr>
      </thead>
      <tbody>
        {#each satirlar as r (r.id)}
          {@const p = partiHaritasi[r.id]}
          {@const alti = r.alti}
          <tr class:alti>
            <th scope="row" class="sol">
              <span class="ad"><i style:background={p?.renk}></i><span><PartiAdi id={r.id} /></span></span>
              {#if !r.kalan}
                <span class="ittifak">{r.ittifak ? ittifakGoster(r.ittifak.ad, true) : t('partiler.ittifaksiz')}</span>
              {/if}
            </th>
            <td class="oy">{ceviri.yuzdeEtiket(r.oy, 1)}<small>{ceviri.oy(r.oySayisi, true)}</small></td>
            <td class="sandalye">
              <b>{r.sandalye}</b>
              {#if alti}
                <span class="aralik-mobil alti-not">{t('partiler.barajAlti')}</span>
              {:else if !Number.isNaN(r.alt) && !r.kalan && r.ust > 0}
                <span class="aralik-mobil">{Math.round(r.alt)}–{Math.round(r.ust)}</span>
              {/if}
              {#if karsilastir && r.fark !== 0}
                <span class="fark" class:arti={r.fark > 0}>{r.fark > 0 ? '+' : '−'}{Math.abs(r.fark)}</span>
              {/if}
            </td>
            <td class="aralik">
              {#if alti}
                <span class="aralik-metin">{t('partiler.barajAlti')}</span>
              {:else if !Number.isNaN(r.alt) && !r.kalan && r.ust > 0}
                <span class="ray" aria-hidden="true">
                  <span class="bant" style:left={x(r.alt)} style:width={`calc(${x(r.ust)} - ${x(r.alt)})`} style:background={p?.renk}></span>
                  <span class="nokta" style:left={x(r.sandalye)} style:background={p?.renk}></span>
                </span>
                <span class="aralik-metin">{Math.round(r.alt)}–{Math.round(r.ust)}</span>
              {/if}
            </td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
  <p class="not">{t('partiler.not')}</p>
</section>

<style>
  .partiler {
    display: grid;
    gap: 8px;
    transition: opacity 250ms var(--ease);
  }

  .partiler.soluk {
    opacity: 0.6;
  }

  .not {
    font-size: var(--t-12);
    color: var(--ikincil);
    line-height: 1.45;
  }

  .kaydir {
    overflow-x: auto;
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
    align-items: baseline;
    gap: 8px;
    line-height: 1.3;
    text-wrap: balance;
  }

  .ad i {
    transform: translateY(1px);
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
    /* Uzun ittifak adı kesilmesin, sarılsın */
    text-wrap: balance;
  }

  td {
    text-align: right;
    color: var(--ikincil);
    white-space: nowrap;
  }

  td.oy small {
    display: block;
    font-size: var(--t-12);
    line-height: 1.2;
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

  .sikisik .aralik-mobil {
    display: block;
  }

  .alti-not {
    white-space: nowrap;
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
