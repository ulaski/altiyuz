<script lang="ts">
  /**
   * Çoğunluk: her ittifakın (ya da ittifaksız partinin) meclis grafiğindeki sandalyesi, 0–600 çubukta
   * 301 / 360 / 400 eşiklerine göre. Çubuk partilere bölünür; altındaki ince çizgi olası aralık
   * (simülasyonların 10'da 9'u). Olasılık yüzdesi gösterilmez; eşiğe uzaklık ve aralık sözle söylenir.
   */
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { ittifakGoster, partiKisa } from '../../lib/gorunum'

  let { baslikli = true }: { baslikli?: boolean } = $props()

  const TOPLAM = 600
  /**
   * İttifak üyeliği en tartışmalı varsayım olan parti (varsayimlar.json `chp-dem`): ikiden çok üyeli bir bloktaysa
   * satıra "CHP hariç N" notu düşülür. İki üyeli blokta öbür partinin sandalyesi zaten çubukta yazar.
   */
  const VARSAYIMSAL_UYE = 'chp'
  const ESIKLER = [301, 360, 400] as const

  const satirlar = $derived.by(() => {
    const oz = durum.aktif
    const s = durum.aktifSandalye
    if (!oz || !s) return []
    const proj = durum.mod === 'simulasyon' ? durum.projeksiyonSandalye : null
    return oz.bloklar
      .map((b) => {
        const parcalar = b.partiler.map((p) => ({ id: p, n: s[p] ?? 0 })).filter((p) => p.n > 0)
        const sandalye = parcalar.reduce((a, p) => a + p.n, 0)
        const fark = proj ? sandalye - b.partiler.reduce((a, p) => a + (proj[p] ?? 0), 0) : 0
        return {
          id: b.id,
          ad: b.partiler.length === 1 && b.id === b.partiler[0] ? partiKisa(b.id) : ittifakGoster(b.ad),
          partiler: b.partiler,
          parcalar,
          sandalye,
          alt: Math.round(b.sandalye.alt),
          ust: Math.round(b.sandalye.ust),
          fark,
          haric:
            b.partiler.length > 2 && (s[VARSAYIMSAL_UYE] ?? 0) > 0 && b.partiler.includes(VARSAYIMSAL_UYE)
              ? sandalye - (s[VARSAYIMSAL_UYE] ?? 0)
              : null,
        }
      })
      .filter((b) => b.sandalye > 0)
      .sort((a, b) => b.sandalye - a.sandalye)
  })

  /** Bloğun en yüksek geçtiği eşiğe göre durum cümlesi */
  function durumMetni(s: number): string {
    if (s === 301 || s === 360 || s === 400) return t('cogunluk.sinirda', { e: s })
    if (s >= 400) return t('cogunluk.ustunde400', { d: s - 400 })
    if (s >= 360) return t('cogunluk.ustunde360', { d: s - 360 })
    if (s >= 301) return t('cogunluk.ustunde301', { d: s - 301 })
    return t('cogunluk.eksik301', { d: 301 - s })
  }

  const ozet = $derived.by(() => {
    const b = satirlar[0]
    if (!b) return ''
    const kaynak = t(durum.mod === 'simulasyon' ? 'cogunluk.kaynakSim' : 'cogunluk.kaynakProj')
    const Kaynak = kaynak.charAt(0).toLocaleUpperCase(ceviri.dil === 'tr' ? 'tr-TR' : 'en-GB') + kaynak.slice(1)
    // Tek hüküm: aralığın tamamı 301'in üstünde / iki yanında / altında
    const anahtar = b.sandalye >= 301 && b.alt >= 301 ? 'ozetKesin' : b.ust >= 301 ? 'ozetBasaBas' : 'ozetYok'
    return t(`cogunluk.${anahtar}`, { ad: b.ad, s: b.sandalye, alt: b.alt, ust: b.ust, kaynak, Kaynak })
  })

  const x = (v: number) => `${(Math.max(0, Math.min(TOPLAM, v)) / TOPLAM) * 100}%`
</script>

<section class="cogunluk" class:soluk={durum.bayat} aria-labelledby="cogunluk-baslik">
  {#if baslikli}
    <h2 id="cogunluk-baslik" class="bolum-baslik">{t('cogunluk.baslik')}</h2>
  {:else}
    <h2 id="cogunluk-baslik" class="gorunmez">{t('cogunluk.baslik')}</h2>
  {/if}
  {#if ozet}<p class="ozet">{ozet}</p>{/if}

  <div class="eksen" aria-hidden="true">
    {#each ESIKLER as e (e)}
      <span class="esik-etiket" class:ana={e === 301} class:saga={e === 400} style:left={x(e)}
        >{e}</span
      >
    {/each}
  </div>
  <ol class="bloklar">
    {#each satirlar as b (b.id)}
      <li>
        <div class="baslik">
          <span class="ad">
            <span class="renkler" aria-hidden="true">
              {#each b.partiler as p (p)}<i style:background={partiHaritasi[p]?.renk}></i>{/each}
            </span>
            {b.ad}
          </span>
          <span class="sayi">
            {#if b.fark !== 0}
              <span class="fark">{b.fark > 0 ? '+' : '−'}{Math.abs(b.fark)}</span>
            {/if}
            <b>{b.sandalye}</b>
          </span>
        </div>
        <div class="ray" role="img" aria-label={`${b.ad}: ${b.sandalye}; ${t('cogunluk.aralikKisa', { alt: b.alt, ust: b.ust })}`}>
          <span class="cubuk">
            {#each b.parcalar as p (p.id)}
              <span class="parca" style:width={x(p.n)} style:background={partiHaritasi[p.id]?.renk}></span>
            {/each}
          </span>
          {#each ESIKLER as e (e)}
            <span class="esik" class:ana={e === 301} style:left={x(e)}></span>
          {/each}
          <span class="aralik" style:left={x(b.alt)} style:width={`calc(${x(b.ust)} - ${x(b.alt)})`}></span>
        </div>
        <p class="not">
          {`${durumMetni(b.sandalye)} · ${t('cogunluk.aralikKisa', { alt: b.alt, ust: b.ust })}`}
          {#if b.haric !== null}
            · <span class="haric">{t('cogunluk.haric', { p: partiKisa(VARSAYIMSAL_UYE), n: b.haric })}</span>
          {/if}
        </p>
      </li>
    {/each}
  </ol>
  <p class="bolum-aciklama">{t('cogunluk.aciklama', { tur: ceviri.sayi(durum.aktif?.mc.tur ?? 5000) })}</p>
</section>

<style>
  .cogunluk {
    display: grid;
    gap: 8px;
    transition: opacity 250ms var(--ease);
  }

  .cogunluk.soluk {
    opacity: 0.6;
  }

  .ozet {
    font-size: var(--t-15);
    line-height: 1.45;
    color: var(--murekkep);
  }

  .eksen {
    position: relative;
    height: 18px;
    margin-top: 6px;
  }

  .esik-etiket {
    position: absolute;
    bottom: 0;
    transform: translateX(-50%);
    font-size: var(--t-12);
    font-weight: 600;
    color: var(--ikincil);
    font-variant-numeric: tabular-nums;
  }

  /* 360 ile 400 birbirine yakın: 400 çizginin sağında başlar */
  .esik-etiket.saga {
    transform: translateX(3px);
  }

  .esik-etiket.ana {
    color: var(--murekkep);
    font-weight: 750;
  }

  .bloklar {
    list-style: none;
    margin: 0;
    padding: 0;
  }

  li {
    padding: 10px 0 12px;
    border-bottom: 1px solid var(--cizgi);
  }

  li:first-child {
    padding-top: 4px;
  }

  .baslik {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
  }

  .ad {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: var(--t-15);
    font-weight: 650;
    min-width: 0;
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

  .sayi {
    display: flex;
    align-items: baseline;
    gap: 8px;
    flex: none;
  }

  .sayi b {
    font-size: var(--t-20);
    font-weight: 750;
    font-variant-numeric: tabular-nums;
  }

  .fark {
    font-size: var(--t-12);
    font-weight: 600;
    color: var(--ikincil);
    font-variant-numeric: tabular-nums;
  }

  .ray {
    position: relative;
    height: 22px;
    margin-top: 6px;
  }

  .cubuk {
    position: absolute;
    inset: 0 0 8px 0;
    display: flex;
    border-radius: 0 4px 4px 0;
    background: var(--cizgi);
    overflow: hidden;
  }

  /* Parçalar arası 2px ayraç genişliğin içinde: çubuğun ucu eşik çizgisine göre kaymaz */
  .parca {
    height: 100%;
    flex: none;
    box-shadow: inset -2px 0 0 var(--zemin);
  }

  .parca:last-child {
    border-radius: 0 4px 4px 0;
    box-shadow: none;
  }

  .esik {
    position: absolute;
    top: -3px;
    bottom: 5px;
    width: 0;
    border-left: 1px dashed var(--murekkep);
    opacity: 0.5;
  }

  .esik.ana {
    border-left: 2px solid var(--murekkep);
    margin-left: -1px;
    opacity: 1;
  }

  .aralik {
    position: absolute;
    bottom: 0;
    height: 4px;
    border-radius: 2px;
    background: var(--ikincil);
    opacity: 0.55;
  }

  .not {
    margin-top: 4px;
    font-size: var(--t-13);
    color: var(--ikincil);
    line-height: 1.4;
  }

  .haric {
    color: var(--murekkep);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }
</style>
