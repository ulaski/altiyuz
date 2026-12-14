<script lang="ts">
  /** Ortalamaya giren son anketler, yeniden eskiye. Şirket adı, yayın varsa kaynağa bağlanır. */
  import { durum } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { partiKisa } from '../../lib/gorunum'
  import { ANKETLER_YOLU } from '../../lib/sayfalar'

  const ILK = 8
  let tumu = $state(false)

  const a = $derived(durum.anketler)

  /** Sütunlar: ortalamada en yüksek altı parti */
  const sutunlar = $derived(
    a
      ? Object.entries(a.partiler)
          .filter(([id]) => id !== 'diger')
          .sort((p, q) => q[1].ort - p[1].ort)
          .slice(0, 6)
          .map(([id]) => id)
      : [],
  )

  const satirlar = $derived(a ? (tumu ? a.anketler : a.anketler.slice(0, ILK)) : [])

  /** Yalnızca geçerli http(s) bağlantıları (kaynak verisi dışarıdan gelir) */
  function guvenliUrl(u: string | null): string | null {
    if (!u || !/^https?:\/\//i.test(u)) return null
    try {
      new URL(u)
    } catch {
      return null
    }
    return u
  }

  const kisaTarih = (iso: string) =>
    new Date(iso).toLocaleDateString(ceviri.dil === 'tr' ? 'tr-TR' : 'en-GB', {
      day: 'numeric',
      month: 'short',
      timeZone: 'UTC',
    })

  function enYuksek(oylar: Record<string, number>) {
    let m = ''
    for (const p of sutunlar) if (oylar[p] !== undefined && (m === '' || oylar[p] > oylar[m])) m = p
    return m
  }
</script>

{#if a && a.anketler.length}
  <section class="son" aria-labelledby="son-baslik">
    <h2 id="son-baslik" class="bolum-baslik">{t('son.baslik')}</h2>
    <p class="bolum-aciklama">{t('son.aciklama')}</p>
    <div class="kaydir">
      <table>
        <thead>
          <tr>
            <th scope="col" class="sirket">{t('son.sirket')}</th>
            {#each sutunlar as p (p)}
              <th scope="col">{partiKisa(p)}</th>
            {/each}
          </tr>
        </thead>
        <tbody>
          {#each satirlar as q, k (q.sirket + q.bitis + k)}
            {@const url = guvenliUrl(q.url)}
            {@const ilk = enYuksek(q.oylar)}
            <tr>
              <th scope="row" class="sirket">
                {#if url}
                  <a href={url} target="_blank" rel="noopener noreferrer nofollow" data-umami-event="dis-link" data-umami-event-hedef="anket">{a.sirketler[q.sirket]?.ad ?? q.sirket}</a>
                {:else}
                  {a.sirketler[q.sirket]?.ad ?? q.sirket}
                {/if}
                <small>
                  {kisaTarih(q.bitis)}{#if q.orneklem}{' · ' + t('son.orneklem', { n: ceviri.sayi(q.orneklem) })}{/if}
                </small>
              </th>
              {#each sutunlar as p (p)}
                <td class:ilk={p === ilk}>{q.oylar[p] === undefined ? '–' : ceviri.sayi(q.oylar[p], 1)}</td>
              {/each}
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
    {#if a.anketler.length > ILK}
      <button type="button" class="dugme-metin" aria-expanded={tumu} onclick={() => (tumu = !tumu)}>
        {tumu ? t('son.daha') : t('son.tumu', { n: a.anketler.length })}
      </button>
    {/if}
    <!-- Arama motorları için üretilen düz sayfa (pipeline/scripts/sayfalar.mjs) -->
    <a class="sayfa-bag" href={ANKETLER_YOLU} data-umami-event="duz-sayfa" data-umami-event-hedef="anketler">{t('son.sayfa')}</a>
  </section>
{/if}

<style>
  .sayfa-bag {
    justify-self: start;
    font-size: var(--t-13);
    font-weight: 600;
    color: var(--murekkep);
  }

  .son {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 6px;
  }

  .kaydir {
    overflow-x: auto;
    margin-top: 4px;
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
    text-align: left;
    padding-left: 0;
  }

  tbody th {
    font-weight: 600;
    padding: 7px 8px 7px 0;
    line-height: 1.25;
    max-width: 9.5em;
  }

  tbody th a {
    color: inherit;
    text-decoration: underline;
    text-decoration-color: var(--cizgi-guclu);
    text-underline-offset: 3px;
  }

  tbody th a:hover {
    text-decoration-color: currentColor;
  }

  small {
    display: block;
    font-size: var(--t-12);
    font-weight: 400;
    color: var(--ikincil);
    white-space: nowrap;
  }

  tbody th,
  td {
    border-bottom: 1px solid var(--cizgi);
  }

  td {
    text-align: right;
    color: var(--ikincil);
    padding-left: 6px;
  }

  td.ilk {
    color: var(--murekkep);
    font-weight: 700;
  }

  .dugme-metin {
    justify-self: start;
    min-height: 44px;
    padding: 0;
    border: 0;
    background: none;
    color: var(--murekkep);
    font: inherit;
    font-size: var(--t-13);
    font-weight: 600;
    text-decoration: underline;
    text-decoration-color: var(--cizgi-guclu);
    text-underline-offset: 3px;
    cursor: pointer;
  }

  .dugme-metin:hover {
    text-decoration-color: currentColor;
  }
</style>
