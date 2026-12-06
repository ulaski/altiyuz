<script lang="ts">
  /**
   * Varsayımlarımız: modelin dayandığı siyasi ve teknik varsayımlar, gerekçeleri ve değişirlerse etkileri.
   * Tek kaynak varsayimlar.json `varsayimlarimiz` (VARSAYIMLAR.md de aynı listeden üretilir).
   */
  import { varsayimlar } from '../../engine/varsayimlar'
  import type { YaziliVarsayim } from '../../engine/tipler'
  import { acilinca } from '../../lib/analitik'
  import { ceviri, t } from '../../lib/i18n.svelte'

  const GRUPLAR = ['ittifak', 'cografya', 'belirsizlik', 'kural'] as const
  const metin = (v: YaziliVarsayim) => (ceviri.dil === 'en' ? v.en : v)
  const gruplar = GRUPLAR.map((g) => ({ g, liste: varsayimlar.varsayimlarimiz.filter((v) => v.grup === g) })).filter(
    (x) => x.liste.length,
  )
</script>

<section class="varsayimlar" id="varsayimlar" aria-labelledby="varsayimlar-baslik">
  <h2 id="varsayimlar-baslik" class="bolum-baslik">{t('varsayim.baslik')}</h2>
  <p class="giris">{t('varsayim.giris')}</p>
  {#each gruplar as { g, liste } (g)}
    <h3>{t(`varsayim.grup.${g}`)}</h3>
    <ul>
      {#each liste as v (v.id)}
        {@const m = metin(v)}
        <li>
          <details data-grup={v.grup} id={`varsayim-${v.id}`}>
            <summary onclick={acilinca('varsayim', { id: v.id })}>{m.baslik}</summary>
            <div class="govde">
              <p>{m.ne}</p>
              <p><b>{t('varsayim.neden')}</b> {m.neden}</p>
              <p><b>{t('varsayim.etki')}</b> {m.etki}</p>
            </div>
          </details>
        </li>
      {/each}
    </ul>
  {/each}
  <p class="tarih">{t('varsayim.guncelleme', { tarih: ceviri.tarih(varsayimlar.surum) })}</p>
</section>

<style>
  .varsayimlar {
    display: grid;
    gap: 8px;
  }

  .giris {
    font-size: var(--t-13);
    line-height: 1.45;
    color: var(--ikincil);
    max-width: 72ch;
  }

  h3 {
    margin-top: 8px;
    font-size: var(--t-12);
    font-weight: 650;
    color: var(--ikincil);
  }

  ul {
    list-style: none;
    margin: 0;
    padding: 0;
    border-top: 1px solid var(--cizgi);
  }

  li {
    border-bottom: 1px solid var(--cizgi);
  }

  summary {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    min-height: 44px;
    padding: 8px 0;
    font-size: var(--t-15);
    font-weight: 600;
    cursor: pointer;
    list-style: none;
  }

  summary::-webkit-details-marker {
    display: none;
  }

  summary::after {
    content: '';
    flex: none;
    width: 8px;
    height: 8px;
    margin-right: 4px;
    border-right: 1.5px solid var(--ikincil);
    border-bottom: 1.5px solid var(--ikincil);
    transform: rotate(45deg) translateY(-2px);
    transition: transform 200ms var(--ease);
  }

  details[open] summary::after {
    transform: rotate(-135deg) translateY(-2px);
  }

  summary:focus-visible {
    outline: 2px solid var(--odak);
    outline-offset: 2px;
  }

  .govde {
    display: grid;
    gap: 6px;
    padding: 0 0 12px;
    font-size: var(--t-13);
    line-height: 1.45;
    max-width: 72ch;
  }

  .govde b {
    font-weight: 650;
  }

  .tarih {
    font-size: var(--t-12);
    color: var(--ikincil);
  }

  @media (prefers-reduced-motion: reduce) {
    summary::after {
      transition: none;
    }
  }
</style>
