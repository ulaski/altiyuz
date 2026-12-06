<script lang="ts">
  /**
   * Sonuç şeridi: 600 sandalyelik yığılmış çubuk, 301 çizgisi ve blok toplamları.
   * Toplamlar uzlaşı meclisindendir (her zaman 600); yanında %90 olası aralık. Çoğunluk alt çizgisi yalnızca
   * aralığın tamamı 301'in üstündeyse çizilir; aralığı 301'in iki yanına uzanan bloğun yanına "başa baş" yazılır.
   * Simülasyonda projeksiyona göre fark gösterilir. `damgali`: tarih, senaryo ve "seçim bugün yapılsa" satırı.
   */
  import { durum, partiHaritasi, PROJEKSIYON_TARIHI } from '../../lib/durum.svelte'
  import { blokToplamlari, ittifakGoster, meclisSirasi } from '../../lib/gorunum'
  import { GUNCEL_SURUM } from '../../lib/gecmis'
  import { ceviri, t } from '../../lib/i18n.svelte'

  let { damgali = false }: { damgali?: boolean } = $props()

  const s = $derived(durum.aktifSandalye)
  const bloklar = $derived(s ? blokToplamlari(s, durum.aktifIttifaklar) : [])
  const projBloklar = $derived(
    durum.mod === 'simulasyon' && durum.projeksiyonSandalye ? blokToplamlari(durum.projeksiyonSandalye, durum.aktifIttifaklar) : null,
  )
  /** Blok kimliğine göre %90 aralık (aktif sonucun MC özetinden) */
  const araliklar = $derived(
    new Map((durum.aktif?.bloklar ?? []).map((b) => [b.id, { alt: Math.round(b.sandalye.alt), ust: Math.round(b.sandalye.ust) }])),
  )
  const senaryoAd = $derived(ceviri.dil === 'en' && durum.senaryo.en ? durum.senaryo.en.ad : durum.senaryo.ad)
  const damga = $derived(
    durum.mod === 'projeksiyon'
      ? t('serit.damgaProj', { tarih: ceviri.tarih(PROJEKSIYON_TARIHI), senaryo: senaryoAd, surum: GUNCEL_SURUM.id })
      : t('serit.damgaSim'),
  )
  const sira = $derived(s ? meclisSirasi(s, durum.aktifIttifaklar).filter((p) => (s[p] ?? 0) > 0) : [])

  function fark(id: string, v: number): number | null {
    if (!projBloklar) return null
    const d = v - (projBloklar.find((b) => b.id === id)?.s ?? 0)
    return d === 0 ? null : d
  }
</script>

{#if s}
  <div class="serit" class:soluk={durum.bayat}>
    <div class="cubuk" role="img" aria-label={bloklar.map((b) => `${ittifakGoster(b.ad, true)} ${b.s}`).join(', ')}>
      {#each sira as p (p)}
        <span style:flex-grow={s[p]} style:background={partiHaritasi[p]?.renk}></span>
      {/each}
      <i class="esik" aria-hidden="true"></i>
    </div>
    <div class="alt">
      <ul>
        {#each bloklar.slice(0, 4) as b (b.id)}
          {@const d = fark(b.id, b.s)}
          {@const a = araliklar.get(b.id)}
          <li class:cogunluk={b.s >= 301 && a !== undefined && a.alt >= 301}>
            <span class="renk" style:background={partiHaritasi[b.partiler[0]]?.renk}></span>
            {ittifakGoster(b.ad, true)}
            <b>{b.s}</b>
            {#if a && a.ust > a.alt}<span class="aralik" aria-label={t('cogunluk.aralikKisa', { alt: a.alt, ust: a.ust })}>{a.alt}–{a.ust}</span>{/if}
            {#if d !== null}<span class="fark">{d > 0 ? '+' : '−'}{Math.abs(d)}</span>{/if}
            {#if a && a.alt < 301 && a.ust >= 301}<span class="basa-bas">{t('serit.basaBas')}</span>{/if}
          </li>
        {/each}
      </ul>
      <span class="esik-not">{t('serit.cogunluk')}</span>
    </div>
    {#if damgali}<p class="damga">{damga}</p>{/if}
  </div>
{:else}
  <!-- Veri gelene kadar şeridin yeri: aynı yapı ve yükseklik, harita veri gelince aşağı kaymasın -->
  <div class="serit bos" aria-hidden="true">
    <div class="cubuk"></div>
    <div class="alt">
      <ul>
        {#each [0, 1, 2, 3] as i (i)}<li>&nbsp;</li>{/each}
      </ul>
      <span class="esik-not">{t('serit.cogunluk')}</span>
    </div>
    {#if damgali}<p class="damga">{damga}</p>{/if}
  </div>
{/if}

<style>
  .serit {
    display: grid;
    gap: 6px;
    transition: opacity 250ms var(--ease);
  }

  .serit.soluk {
    opacity: 0.6;
  }

  .cubuk {
    position: relative;
    display: flex;
    gap: 1px;
    height: 12px;
    border-radius: 4px;
    overflow: hidden;
    background: var(--cizgi);
  }

  .cubuk span {
    flex-basis: 0;
    transition: flex-grow 300ms var(--ease);
  }

  .esik {
    position: absolute;
    left: calc(301 / 600 * 100%);
    top: -2px;
    bottom: -2px;
    width: 2px;
    margin-left: -1px;
    background: var(--murekkep);
  }

  .alt {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12px;
  }

  ul {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-wrap: wrap;
    gap: 2px 14px;
    font-size: var(--t-13);
    font-weight: 600;
  }

  li {
    display: flex;
    align-items: baseline;
    gap: 5px;
  }

  .renk {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    align-self: center;
  }

  b {
    font-weight: 780;
  }

  li.cogunluk b {
    text-decoration: underline;
    text-decoration-thickness: 2px;
    text-underline-offset: 3px;
  }

  .fark,
  .aralik {
    font-size: var(--t-12);
    font-weight: 500;
    color: var(--ikincil);
    font-variant-numeric: tabular-nums;
  }

  .basa-bas {
    font-size: var(--t-12);
    font-weight: 650;
    padding: 0 5px;
    border: 1px solid var(--cizgi-guclu);
    border-radius: 4px;
  }

  .damga {
    font-size: var(--t-12);
    color: var(--ikincil);
  }

  /* Yer tutucu satırlar gerçek blok satırları kadar geniş: dar ekranda her biri ayrı satıra düşer */
  .bos li {
    width: 11em;
    border-radius: 4px;
    background: var(--cizgi);
    opacity: 0.5;
  }

  .esik-not {
    font-size: var(--t-12);
    color: var(--ikincil);
    white-space: nowrap;
  }
</style>
