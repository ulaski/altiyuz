<script lang="ts">
  /**
   * Seçili bölgenin profili: yaş ve eğitim yapısı (Türkiye ortalamasıyla), öğrenci, emekli, göç, gelişmişlik
   * ve en çok benzeyen bölgeler. Projeksiyonun demografik eğilimleri bu verilerle hesaplanır.
   */
  import { acilinca } from '../../lib/analitik'
  import { durum } from '../../lib/durum.svelte'
  import { haritayaGit } from '../../lib/haritayaGit'
  import { ceviri, t, type Anahtar } from '../../lib/i18n.svelte'

  let { i }: { i: number } = $props()

  const veri = $derived(durum.veri!)
  const bolge = $derived(veri.bolgeler[i])
  const p = $derived(bolge.profil)
  const ort = $derived(veri.profil.ortalama)

  const gruplar = $derived([
    { baslik: 'profil.yas' as Anahtar, onek: 'profil.yas', deger: p.yas, ort: ort.yas },
    { baslik: 'profil.egitim' as Anahtar, onek: 'profil.egitim', deger: p.egitim, ort: ort.egitim },
  ])

  const benzerler = $derived(
    bolge.benzer
      .map((id) => veri.bolgeler.findIndex((b) => b.id === id))
      .filter((j) => j >= 0)
      .map((j) => ({ j, ad: veri.bolgeler[j].ad })),
  )

  const y = (v: number) => ceviri.yuzdeEtiket(v)
</script>

<details class="profil">
  <summary onclick={acilinca('ayrinti', { bolum: 'bolge-profili' })}>
    <h4>{t('profil.baslik')}</h4>
    <span class="ozet">
      {t('profil.ozet', { u: y(p.egitim[3]), ut: y(ort.egitim[3]), y: y(p.yas[4]), yt: y(ort.yas[4]), s: p.segeSira })}
    </span>
  </summary>
  <p class="aciklama">{t('profil.aciklama')}</p>

  <div class="gruplar">
    {#each gruplar as g (g.baslik)}
      {@const olcek = Math.max(...g.deger, ...g.ort) * 1.1}
      <div class="grup">
        <h5>{t(g.baslik)}</h5>
        <ul>
          {#each g.deger as v, k (k)}
            <li>
              <span class="etiket">{t(`${g.onek}${k}` as Anahtar)}</span>
              <span class="cubuk" aria-hidden="true">
                <span class="dolu" style:width="{(v / olcek) * 100}%"></span>
                <span class="ort" style:left="{(g.ort[k] / olcek) * 100}%"></span>
              </span>
              <span class="deger">{y(v)}</span>
              <span class="tr">{t('profil.turkiye', { v: y(g.ort[k]) })}</span>
            </li>
          {/each}
        </ul>
      </div>
    {/each}
  </div>

  <dl>
    <div>
      <dt>{t('profil.ogrenci')}</dt>
      <dd>{ceviri.yuzdeEtiket(p.ogrenci, 1)}<small>{t('profil.turkiye', { v: ceviri.yuzdeEtiket(ort.ogrenci, 1) })}</small></dd>
    </div>
    <div>
      <dt>{t('profil.emekli')}</dt>
      <dd>{y(p.emekli)}<small>{t('profil.turkiye', { v: y(ort.emekli) })}</small></dd>
    </div>
    <div>
      <dt>{t('profil.gocmen')}</dt>
      <dd>{y(p.gocmen)}<small>{t('profil.turkiye', { v: y(ort.gocmen) })}</small></dd>
    </div>
    <div>
      <dt>{t('profil.sege')}</dt>
      <dd>{t('profil.segeDeger', { s: p.segeSira })}</dd>
    </div>
    <div>
      <dt>{t('profil.yogunluk')}</dt>
      <dd>{t('profil.yogunlukDeger', { v: ceviri.sayi(p.yogunluk) })}</dd>
    </div>
  </dl>

  {#if benzerler.length}
    <div class="benzer">
      <h5>{t('profil.benzer')}</h5>
      <ul>
        {#each benzerler as b (b.j)}
          <li><button type="button" onclick={() => (durum.bolgeSec(b.j, 'benzer'), haritayaGit())}>{b.ad}</button></li>
        {/each}
      </ul>
    </div>
  {/if}

  <p class="kaynak">{t('profil.kaynak', { k: veri.profil.kaynak, y: veri.profil.yil })}</p>
</details>

<style>
  .profil {
    min-width: 0;
    margin-top: 4px;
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

  h4 {
    font-size: var(--t-15);
    font-weight: 700;
  }

  h5 {
    font-size: var(--t-12);
    font-weight: 600;
    color: var(--ikincil);
    margin-bottom: 4px;
  }

  .ozet {
    grid-column: 1 / -1;
    font-size: var(--t-13);
    color: var(--ikincil);
  }

  .aciklama,
  .kaynak {
    font-size: var(--t-13);
    color: var(--ikincil);
    margin-bottom: 10px;
  }

  .kaynak {
    font-size: var(--t-12);
    margin: 12px 0 8px;
  }

  .gruplar {
    display: grid;
    gap: 14px;
  }

  ul {
    list-style: none;
    margin: 0;
    padding: 0;
  }

  .grup li {
    display: grid;
    grid-template-columns: 7.5em minmax(48px, 1fr) 2.6em 6.4em;
    align-items: center;
    column-gap: 10px;
    min-height: 30px;
    font-size: var(--t-13);
  }

  .etiket {
    color: var(--murekkep);
  }

  .cubuk {
    position: relative;
    height: 10px;
    border-radius: 0 4px 4px 0;
    background: var(--cizgi);
  }

  .dolu {
    position: absolute;
    inset: 0 auto 0 0;
    border-radius: 0 4px 4px 0;
    background: var(--murekkep);
    opacity: 0.72;
  }

  .ort {
    position: absolute;
    top: -3px;
    bottom: -3px;
    width: 2px;
    margin-left: -1px;
    background: var(--murekkep);
    box-shadow: 0 0 0 1.5px var(--yuzey);
  }

  .deger {
    text-align: right;
    font-variant-numeric: tabular-nums;
    font-weight: 600;
  }

  .tr {
    font-size: var(--t-12);
    color: var(--ikincil);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }

  small {
    display: block;
    font-size: var(--t-12);
    font-weight: 400;
    color: var(--ikincil);
  }

  dl {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
    gap: 10px 16px;
    margin: 16px 0 0;
  }

  dt {
    font-size: var(--t-12);
    color: var(--ikincil);
  }

  dd {
    margin: 2px 0 0;
    font-size: var(--t-15);
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    line-height: 1.2;
  }

  .benzer {
    margin-top: 16px;
  }

  .benzer ul {
    display: flex;
    flex-wrap: wrap;
    gap: 6px 16px;
  }

  .benzer button {
    min-height: 44px;
    padding: 0;
    border: 0;
    background: none;
    color: var(--murekkep);
    font: inherit;
    font-size: var(--t-15);
    font-weight: 600;
    text-decoration: underline;
    text-decoration-color: var(--cizgi-guclu);
    text-underline-offset: 3px;
    cursor: pointer;
  }

  .benzer button:hover {
    text-decoration-color: currentColor;
  }
</style>
