<script lang="ts">
  /**
   * Seçili seçim bölgesinin ayrıntısı. Oy: bütün simülasyonlarda bölge oy payının ortancası (D'Hondt tablosuyla
   * aynı sayılar), oya göre sıralı; "Aralık" aynı payın %90 olası aralığı. Sandalye meclis grafiğindeki uzlaşı
   * meclisinden, "ort." bütün simülasyonların ortalama sandalyesi. Altında seçmen, katılım, D'Hondt hesabı
   * ve bölge profili.
   */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { bolgeYolu } from '../../lib/sayfalar'
  import BolgeProfili from './BolgeProfili.svelte'
  import DhondtTablosu from './DhondtTablosu.svelte'
  import PartiAdi from './PartiAdi.svelte'

  let { i, kisa = false, baslikli = true }: { i: number; kisa?: boolean; baslikli?: boolean } = $props()

  const bolge = $derived(durum.veri!.bolgeler[i])

  /** Beklenen (merkez senaryo) bölge katılımı */
  const katilim = $derived(durum.aktifMerkez?.katilim[i] ?? NaN)

  /** Bu bölgedeki oylar (yurt dışı payı dahil; bkz. durum.aktifOylar) */
  const bolgeOylar = $derived.by(() => {
    const o = durum.aktifOylar
    if (!o) return null
    const K = o.partiler.length
    const satir = o.bolgeOy.subarray(i * K, (i + 1) * K)
    let toplam = 0
    for (let k = 0; k < K; k++) toplam += satir[k]
    return { partiler: o.partiler, satir, toplam }
  })

  const satirlar = $derived.by(() => {
    const oz = durum.aktif
    const m = durum.aktifMerkez
    const uzlasi = durum.aktifBolgeSandalye
    if (!m) return []
    const Kt = uzlasi?.partiler.length ?? 0
    const K = m.partiler.length
    return m.partiler
      .map((id, k) => {
        const kk = oz ? oz.mc.partiler.indexOf(id) : -1
        const Km = oz ? oz.mc.partiler.length : 0
        const kt = uzlasi ? uzlasi.partiler.indexOf(id) : -1
        const ko = bolgeOylar ? bolgeOylar.partiler.indexOf(id) : -1
        const oy = ko >= 0 ? bolgeOylar!.satir[ko] : NaN
        return {
          id,
          pay: ko >= 0 ? oy / bolgeOylar!.toplam : m.bolgePay[i * K + k],
          oy,
          // Meclis grafiğindeki uzlaşı meclisinin bu bölgedeki sandalyesi
          vekil: kt >= 0 ? uzlasi!.v[i * Kt + kt] : 0,
          beklenen: oz && kk >= 0 ? oz.mc.bolgeOrtSandalye[i * Km + kk] : m.bolgeSandalye[i * K + k],
          ortanca: oz && kk >= 0 ? oz.mc.bolgePayOrtanca[i * Km + kk] : NaN,
          alt: oz && kk >= 0 ? oz.mc.bolgePayAlt[i * Km + kk] : NaN,
          ust: oz && kk >= 0 ? oz.mc.bolgePayUst[i * Km + kk] : NaN,
        }
      })
      .filter((s) => s.vekil > 0 || s.beklenen >= 0.05 || s.pay >= 0.03 || s.ortanca >= 0.02)
      .sort((a, b) => b.pay - a.pay || b.vekil - a.vekil)
  })

  /** %90 aralık: %10'un altındaki paylarda bir ondalık */
  const aralik = (alt: number, ust: number) => {
    const b = ust < 0.1 ? 1 : 0
    return `${ceviri.yuzdeEtiket(alt, b)}–${ceviri.yuzde(ust, b)}`
  }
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
        <th scope="col">{t('bolge.aralik')}</th>
        <th scope="col">{t('bolge.vekil')}</th>
      </tr>
    </thead>
    <tbody>
      {#each satirlar as s (s.id)}
        <tr>
          <th scope="row"
            ><i style:background={partiHaritasi[s.id]?.renk}></i><PartiAdi id={s.id} {kisa} /></th
          >
          <td>
            {ceviri.yuzdeEtiket(s.pay, 1)}
            {#if !Number.isNaN(s.oy)}<small>{ceviri.oy(s.oy, true)}</small>{/if}
          </td>
          <td>
            {#if Number.isNaN(s.alt)}–{:else}{aralik(s.alt, s.ust)}{/if}
          </td>
          <td class="guclu">
            {s.vekil}
            <small>{t('bolge.ortalama', { s: ceviri.sayi(s.beklenen, 1) })}</small>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
  <p class="secmen">
    {t('bolge.secmen', {
      s: ceviri.oy(bolge.secmen),
      k: Number.isNaN(katilim) ? '–' : ceviri.yuzdeEtiket(katilim, 1),
      tarih: ceviri.tarih(durum.veri?.secim.tarih ?? '2028-05-07'),
    })}
  </p>
  <!-- Arama motorları için üretilen düz sayfa (pipeline/scripts/sayfalar.mjs) -->
  <a class="sayfa-bag" href={bolgeYolu(bolge.id)} data-umami-event="duz-sayfa" data-umami-event-hedef="bolge">{t('bolge.sayfa')}</a>
  <DhondtTablosu {i} />
  <BolgeProfili {i} />
</div>

<style>
  .detay {
    min-width: 0;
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
    line-height: 1.15;
  }

  td.guclu {
    color: var(--murekkep);
    font-weight: 700;
    line-height: 1.15;
  }

  .sayfa-bag {
    display: inline-block;
    margin: 2px 0 10px;
    font-size: var(--t-13);
    font-weight: 600;
    color: var(--murekkep);
  }

  .secmen {
    margin-top: 8px;
    font-size: var(--t-12);
    color: var(--ikincil);
  }

  td small {
    display: block;
    font-size: var(--t-12);
    font-weight: 400;
    color: var(--ikincil);
  }
</style>
