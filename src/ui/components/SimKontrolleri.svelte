<script lang="ts">
  /**
   * Kullanıcı senaryosu: oy sürgüleri, ittifak seçimi, baraj, tarihsel sapma.
   * Her parti satırında sürgü + sayı kutusu + ittifak seçici aynı düzende.
   */
  import { birKez } from '../../lib/analitik'
  import { durum, partiHaritasi } from '../../lib/durum.svelte'
  import { kaydirmaKorumasi } from '../../lib/kaydirmaKorumasi'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { ittifakGoster, partiAd, partiKisa } from '../../lib/gorunum'

  const toplam = $derived(durum.simToplam)
  // Sıra yalnızca açılışta belirlenir; sürgü oynarken satırlar yer değiştirmesin.
  // Sonradan eklenen partiler Diğer'in hemen üstüne, eklenme sırasıyla gelir.
  const acilisSirasi = [...durum.simPartiler]
    .sort(
      (a, b) =>
        Number(a.taban.tur === 'kalan') - Number(b.taban.tur === 'kalan') ||
        (durum.sim.hedef[b.id] ?? 0) - (durum.sim.hedef[a.id] ?? 0),
    )
    .map((p) => p.id)
  const satirlar = $derived.by(() => {
    const etkin = durum.simPartiler
    const bul = (id: string) => etkin.find((p) => p.id === id)
    const kalan = etkin.filter((p) => p.taban.tur === 'kalan')
    const acilista = acilisSirasi.map(bul).filter((p) => p !== undefined && p.taban.tur !== 'kalan')
    const sonradan = durum.sim.ekli.filter((id) => !acilisSirasi.includes(id)).map(bul)
    return [...acilista, ...sonradan, ...kalan].filter((p) => p !== undefined)
  })
  const ekMi = (id: string) => durum.sim.ekli.includes(id)
  const doluIttifaklar = $derived(durum.sim.ittifaklar.filter((i) => i.partiler.length > 0))

  /** Analitik: her ayar türünün ilk kullanımı (sürgü her kıpırdadığında değil) */
  const degisti = (ayar: 'oy' | 'ittifak' | 'ittifakAdi' | 'parti' | 'tamamla' | 'baraj' | 'katilim' | 'sapma' | 'sifirla') =>
    birKez(`sim:${ayar}`, 'sim-degisti', { ayar })

  function ittifakId(parti: string): string {
    return durum.sim.ittifaklar.find((i) => i.partiler.includes(parti))?.id ?? ''
  }

  function oyAyarla(id: string, v: number) {
    if (!Number.isFinite(v)) return
    degisti('oy')
    durum.sim.hedef[id] = Math.round(Math.max(0, Math.min(50, v)) * 10) / 10
  }

  /** Sayı kutusu: "12,5" ve "12.5" kabul; geçersizse eski değere dön */
  function kutudan(id: string, el: HTMLInputElement) {
    const v = Number(el.value.replace(',', '.').trim())
    if (el.value.trim() === '' || !Number.isFinite(v)) {
      el.value = ceviri.sayi(durum.sim.hedef[id] ?? 0, 1)
      return
    }
    oyAyarla(id, v)
    el.value = ceviri.sayi(durum.sim.hedef[id] ?? 0, 1)
  }

  /** Gösterilen katılım: kullanıcı değiştirmediyse 2023 bölge katılımlarının ulusal karşılığı */
  const katilim = $derived(durum.sim.katilim ?? Math.round(durum.varsayilanKatilim * 10) / 10)
  /** Yurt içi kayıtlı seçmen tahmini (katılım yurt içi için) */
  const secmenToplam = $derived(durum.veri?.bolgeler.reduce((a, b) => a + b.secmen, 0) ?? 0)
</script>

<section class="sim" aria-labelledby="sim-baslik">
  <div class="ust">
    <h2 id="sim-baslik" class="bolum-baslik">{t('sim.baslik')}</h2>
    <button class="ikincil" onclick={() => (degisti('sifirla'), durum.simSifirla())}>{t('sim.sifirla')}</button>
  </div>
  <p class="bolum-aciklama">{t('sim.anlik')}</p>

  <fieldset>
    <legend>{t('sim.oylar')}</legend>
    <p class="not">{t('sim.oylarAciklama')} {t('sim.ittifaklarAciklama')}</p>
    <ul class="satirlar">
      {#each satirlar as p (p.id)}
        {@const v = durum.sim.hedef[p.id] ?? 0}
        {@const kalan = p.taban.tur === 'kalan'}
        <li>
          <span class="ad">
            <label for="oy-{p.id}" title={partiAd(p.id)}><i style:background={p.renk}></i>{partiKisa(p.id)}</label>
            {#if ekMi(p.id)}
              <button
                type="button"
                class="cikar"
                aria-label={t('sim.partiCikar', { parti: partiAd(p.id) })}
                title={t('sim.partiCikar', { parti: partiAd(p.id) })}
                onclick={() => (degisti('parti'), durum.partiCikar(p.id))}
              >
                <svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="M3 3l6 6M9 3l-6 6" /></svg>
              </button>
            {/if}
          </span>
          <input
            id="oy-{p.id}"
            class="surgu"
            type="range"
            use:kaydirmaKorumasi
            min="0"
            max="50"
            step="0.1"
            value={v}
            style:--dolu={`${(v / 50) * 100}%`}
            style:--renk={p.renk}
            oninput={(e) => oyAyarla(p.id, +(e.currentTarget as HTMLInputElement).value)}
          />
          <input
            class="sayi"
            type="text"
            inputmode="decimal"
            autocomplete="off"
            aria-label={`${partiAd(p.id)} ${t('partiler.oy')} (%)`}
            value={ceviri.sayi(v, 1)}
            onchange={(e) => kutudan(p.id, e.currentTarget as HTMLInputElement)}
            onkeydown={(e) => {
              if (e.key === 'Enter') kutudan(p.id, e.currentTarget as HTMLInputElement)
            }}
          />
          {#if !kalan}
            <select
              aria-label={`${partiAd(p.id)}: ${t('sim.ittifaklar')}`}
              value={ittifakId(p.id)}
              onchange={(e) => {
                const val = (e.currentTarget as HTMLSelectElement).value
                durum.ittifakAta(p.id, val === '' ? null : val)
                degisti('ittifak')
              }}
            >
              <option value="">{t('sim.ittifaksiz')}</option>
              {#each durum.sim.ittifaklar as i (i.id)}
                <option value={i.id}>{ittifakGoster(i.ad, true)}</option>
              {/each}
              <option value="__yeni">+ {t('sim.yeniIttifak')}</option>
            </select>
          {:else}
            <span class="bos"></span>
          {/if}
        </li>
      {/each}
    </ul>
    {#if durum.eklenebilir.length}
      <div class="ekle">
        <select
          aria-label={t('sim.partiEkle')}
          value=""
          onchange={(e) => {
            const el = e.currentTarget as HTMLSelectElement
            if (el.value) {
              durum.partiEkle(el.value)
              degisti('parti')
            }
            el.value = ''
          }}
        >
          <option value="" disabled>+ {t('sim.partiEkle')}</option>
          {#each durum.eklenebilir as p (p.id)}
            <option value={p.id}>{partiAd(p.id)} ({p.kisa})</option>
          {/each}
        </select>
        <p class="not">{t('sim.partiEkleAciklama')}</p>
      </div>
    {/if}
    <div class="toplam" class:uyari={Math.abs(toplam - 100) > 0.05}>
      <p>
        <b>{t('sim.toplam', { t: ceviri.sayi(toplam, 1) })}</b>
        {#if Math.abs(toplam - 100) > 0.05}<span>{t('sim.olceklendi')}</span>{/if}
      </p>
      {#if Math.abs(toplam - 100) > 0.05}
        <button class="ikincil" onclick={() => (degisti('tamamla'), durum.simNormalize())}>{t('sim.tamamla')}</button>
      {/if}
    </div>
  </fieldset>

  {#if doluIttifaklar.length}
    <fieldset>
      <legend>{t('sim.ittifakAdlari')}</legend>
      <p class="not">{t('sim.ittifakAdlariAciklama')}</p>
      <ul class="adlar">
        {#each doluIttifaklar as i (i.id)}
          <li>
            <input
              class="ad-kutusu"
              type="text"
              maxlength="40"
              autocomplete="off"
              spellcheck="false"
              aria-label={t('sim.ittifakAdi', { partiler: i.partiler.map(partiKisa).join(', ') })}
              value={ittifakGoster(i.ad)}
              onchange={(e) => {
                const el = e.currentTarget as HTMLInputElement
                durum.ittifakAdiDegistir(i.id, el.value)
                el.value = ittifakGoster(i.ad)
                degisti('ittifakAdi')
              }}
              onkeydown={(e) => {
                if (e.key === 'Enter') (e.currentTarget as HTMLInputElement).blur()
              }}
            />
            <small>
              <span class="uyeler" aria-hidden="true">
                {#each i.partiler as p (p)}<i style:background={partiHaritasi[p]?.renk}></i>{/each}
              </span>
              {i.partiler.map(partiKisa).join(', ')}
            </small>
          </li>
        {/each}
      </ul>
    </fieldset>
  {/if}

  <fieldset class="baraj">
    <legend>{t('sim.baraj')}</legend>
    <div class="baraj-satir">
      <input
        type="range"
            use:kaydirmaKorumasi
        class="surgu"
        min="0"
        max="10"
        step="0.5"
        value={durum.sim.baraj}
        aria-label={t('sim.baraj')}
        style:--dolu={`${(durum.sim.baraj / 10) * 100}%`}
        style:--renk="var(--murekkep)"
        oninput={(e) => {
          durum.sim.baraj = +(e.currentTarget as HTMLInputElement).value
          degisti('baraj')
        }}
      />
      <output>{t('sim.barajDeger', { b: ceviri.sayi(durum.sim.baraj, durum.sim.baraj % 1 ? 1 : 0) })}</output>
    </div>
  </fieldset>

  <fieldset class="baraj">
    <legend>{t('sim.katilim')}</legend>
    <div class="baraj-satir">
      <input
        type="range"
            use:kaydirmaKorumasi
        class="surgu"
        min="70"
        max="95"
        step="0.5"
        value={katilim}
        aria-label={t('sim.katilim')}
        style:--dolu={`${((katilim - 70) / 25) * 100}%`}
        style:--renk="var(--murekkep)"
        oninput={(e) => {
          durum.sim.katilim = +(e.currentTarget as HTMLInputElement).value
          degisti('katilim')
        }}
      />
      <output>{ceviri.yuzdeEtiket(katilim / 100, 1)}</output>
    </div>
    <p class="not">
      {t('sim.katilimAciklama', { s: ceviri.oy(secmenToplam), tarih: ceviri.tarih(durum.veri?.secim.tarih ?? '2028-05-07') })}
      {#if durum.sim.katilim !== null}
        <button type="button" class="metin-dugme" onclick={() => ((durum.sim.katilim = null), degisti('katilim'))}>{t('sim.katilim2023')}</button>
      {/if}
    </p>
  </fieldset>

  <label class="anahtar">
    <input type="checkbox" bind:checked={durum.sim.sapma} onchange={() => degisti('sapma')} />
    <span class="dugme" aria-hidden="true"></span>
    <span>
      <b>{t('sim.sapma')}</b>
      <small>{t('sim.sapmaAciklama', durum.sapmaPartileri)}</small>
    </span>
  </label>
</section>

<style>
  .sim {
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 14px;
  }

  .ust {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }

  .ikincil {
    height: 44px;
    padding: 0 14px;
    border: 1px solid var(--cizgi-guclu);
    border-radius: var(--r-m);
    background: var(--yuzey);
    font-size: var(--t-13);
    font-weight: 650;
  }

  .ikincil:hover {
    border-color: var(--murekkep);
  }

  fieldset {
    border: 0;
    margin: 0;
    padding: 0;
    /* fieldset varsayılanı min-content: büyük metinde sayfayı genişletmesin */
    min-inline-size: 0;
    display: grid;
    grid-template-columns: minmax(0, 1fr);
    gap: 6px;
  }

  legend {
    font-size: var(--t-15);
    font-weight: 700;
    padding: 0;
  }

  .not {
    font-size: var(--t-12);
    color: var(--ikincil);
  }

  .adlar {
    list-style: none;
    margin: 4px 0 0;
    padding: 0;
    display: grid;
    gap: 8px;
  }

  .adlar li {
    display: grid;
    gap: 4px;
  }

  .adlar small {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: var(--t-12);
    color: var(--ikincil);
  }

  .adlar .uyeler {
    display: flex;
    gap: 3px;
  }

  .adlar .uyeler i {
    width: 8px;
    height: 8px;
    border-radius: 50%;
  }

  .ad-kutusu {
    min-width: 0;
    height: 44px;
    padding: 0 10px;
    border: 1px solid var(--cizgi-guclu);
    border-radius: var(--r-s);
    background: var(--yuzey);
    font-size: var(--t-15);
    font-weight: 650;
  }

  .satirlar {
    list-style: none;
    margin: 4px 0 0;
    padding: 0;
    display: grid;
  }

  /* Dar kapta iki satır: ad · kutu · ittifak, altında tam genişlik sürgü */
  .satirlar li {
    display: grid;
    /* Ad kısa (parti kısaltması); ittifak listesine daha çok yer, adı kesilmesin. Sütunlar her satırda aynı hizada */
    grid-template-columns: minmax(max-content, 5.5em) auto minmax(124px, 1fr);
    grid-template-areas:
      'ad sayi ittifak'
      'surgu surgu surgu';
    column-gap: 8px;
    align-items: center;
    padding-top: 8px;
    border-bottom: 1px solid var(--cizgi);
  }

  .satirlar li > .ad {
    grid-area: ad;
  }

  .satirlar li > .surgu {
    grid-area: surgu;
  }

  .satirlar li > .sayi {
    grid-area: sayi;
  }

  .satirlar li > select,
  .satirlar li > .bos {
    grid-area: ittifak;
  }

  /* Büyük metin: ittifak listesi kendi satırına iner */
  @container ad-kabi (max-width: 16em) {
    .satirlar li {
      grid-template-columns: minmax(0, 1fr) auto;
      grid-template-areas:
        'ad sayi'
        'ittifak ittifak'
        'surgu surgu';
      row-gap: 6px;
    }
  }

  @container ad-kabi (min-width: 560px) {
    .satirlar li {
      grid-template-columns: minmax(84px, auto) minmax(0, 1fr) auto minmax(124px, 11rem);
      grid-template-areas: 'ad surgu sayi ittifak';
      column-gap: 12px;
      padding-top: 0;
    }
  }

  .ad {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 650;
    font-size: var(--t-15);
    white-space: nowrap;
  }

  .ad label {
    display: flex;
    align-items: center;
    gap: 8px;
    min-width: 0;
  }

  .cikar {
    display: grid;
    place-items: center;
    width: 32px;
    height: 32px;
    margin: -6px 0;
    padding: 0;
    border: 0;
    border-radius: var(--r-s);
    background: none;
    color: var(--ikincil);
    cursor: pointer;
  }

  .cikar:hover {
    background: var(--yuzey-2);
    color: var(--murekkep);
  }

  .cikar path {
    stroke: currentColor;
    stroke-width: 1.6;
    stroke-linecap: round;
  }

  .ekle {
    display: grid;
    gap: 6px;
    padding-top: 10px;
  }

  .ekle select {
    max-width: 280px;
    font-size: var(--t-15);
    font-weight: 600;
  }

  .ad i {
    width: 10px;
    height: 10px;
    border-radius: 3px;
    flex: none;
  }

  .surgu {
    appearance: none;
    width: 100%;
    height: 44px;
    background: transparent;
    margin: 0;
  }

  .surgu::-webkit-slider-runnable-track {
    height: 6px;
    border-radius: 3px;
    background: linear-gradient(90deg, var(--renk) var(--dolu), var(--cizgi) var(--dolu));
  }

  .surgu::-moz-range-track {
    height: 6px;
    border-radius: 3px;
    background: linear-gradient(90deg, var(--renk) var(--dolu), var(--cizgi) var(--dolu));
  }

  .surgu::-webkit-slider-thumb {
    appearance: none;
    width: 22px;
    height: 22px;
    margin-top: -8px;
    border-radius: 50%;
    background: var(--yuzey);
    border: 2px solid var(--murekkep);
    box-shadow: 0 1px 3px rgb(22 24 29 / 0.2);
  }

  .surgu::-moz-range-thumb {
    width: 18px;
    height: 18px;
    border-radius: 50%;
    background: var(--yuzey);
    border: 2px solid var(--murekkep);
  }

  /* "29,2" büyük metinde de sığsın: genişlik yazı boyutuyla büyür */
  .sayi {
    width: max(72px, calc(4.5ch + 18px));
    height: 44px;
    padding: 0 8px;
    text-align: right;
    border: 1px solid var(--cizgi-guclu);
    border-radius: var(--r-s);
    background: var(--yuzey);
    font-size: var(--t-15);
    font-weight: 650;
    appearance: textfield;
  }

  .sayi::-webkit-inner-spin-button {
    appearance: none;
  }

  select {
    width: 100%;
    height: 44px;
    padding: 0 26px 0 8px;
    border: 1px solid var(--cizgi-guclu);
    border-radius: var(--r-s);
    background: var(--yuzey)
      url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%23575c66' stroke-width='1.5'/%3E%3C/svg%3E")
      no-repeat right 9px center;
    appearance: none;
    font-size: var(--t-13);
    text-overflow: ellipsis;
  }

  .toplam {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    font-size: var(--t-13);
    color: var(--ikincil);
    padding-top: 4px;
  }

  .toplam p {
    display: grid;
    gap: 2px;
  }

  .toplam.uyari b {
    color: var(--uyari);
  }

  .toplam .ikincil {
    flex: none;
  }

  .metin-dugme {
    padding: 0;
    border: 0;
    background: none;
    color: var(--murekkep);
    font: inherit;
    font-weight: 600;
    text-decoration: underline;
    text-decoration-color: var(--cizgi-guclu);
    text-underline-offset: 3px;
    cursor: pointer;
  }

  .metin-dugme:hover {
    text-decoration-color: currentColor;
  }

  .baraj-satir {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(64px, auto);
    gap: 12px;
    align-items: center;
  }

  output {
    font-weight: 750;
    font-size: var(--t-17);
    text-align: right;
  }

  .anahtar {
    display: grid;
    grid-template-columns: 44px 1fr;
    gap: 12px;
    align-items: start;
    cursor: pointer;
  }

  .anahtar input {
    position: absolute;
    opacity: 0;
    width: 1px;
    height: 1px;
  }

  .dugme {
    width: 44px;
    height: 26px;
    border-radius: 13px;
    background: var(--cizgi-guclu);
    position: relative;
    transition: background 200ms var(--ease);
  }

  .dugme::after {
    content: '';
    position: absolute;
    top: 3px;
    left: 3px;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: var(--yuzey);
    box-shadow: 0 1px 2px rgb(22 24 29 / 0.25);
    transition: transform 200ms var(--ease);
  }

  .anahtar input:checked + .dugme {
    background: var(--murekkep);
  }

  .anahtar input:checked + .dugme::after {
    transform: translateX(18px);
  }

  .anahtar input:focus-visible + .dugme {
    outline: 2px solid var(--odak);
    outline-offset: 2px;
  }

  .anahtar b {
    display: block;
    font-size: var(--t-15);
  }

  .anahtar small {
    display: block;
    font-size: var(--t-12);
    color: var(--ikincil);
    line-height: 1.4;
  }

</style>
