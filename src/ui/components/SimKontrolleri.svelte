<script lang="ts">
  /**
   * Kullanıcı senaryosu: oy sürgüleri, ittifak seçimi, baraj, tarihsel sapma.
   * Her parti satırında sürgü + sayı kutusu + ittifak seçici aynı düzende.
   */
  import { durum, partiler } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'

  const toplam = $derived(partiler.reduce((a, p) => a + (durum.sim.hedef[p.id] ?? 0), 0))
  // Sıra yalnızca açılışta belirlenir; sürgü oynarken satırlar yer değiştirmesin
  const sabitSira = [...partiler]
    .sort(
      (a, b) =>
        Number(a.taban.tur === 'kalan') - Number(b.taban.tur === 'kalan') ||
        (durum.sim.hedef[b.id] ?? 0) - (durum.sim.hedef[a.id] ?? 0),
    )
    .map((p) => p.id)
  const satirlar = $derived(sabitSira.map((id) => partiler.find((p) => p.id === id)!))

  function ittifakId(parti: string): string {
    return durum.sim.ittifaklar.find((i) => i.partiler.includes(parti))?.id ?? ''
  }

  function oyAyarla(id: string, v: number) {
    if (!Number.isFinite(v)) return
    durum.sim.hedef[id] = Math.round(Math.max(0, Math.min(60, v)) * 10) / 10
  }
</script>

<section class="sim" aria-labelledby="sim-baslik">
  <div class="ust">
    <h2 id="sim-baslik" class="bolum-baslik">{t('sim.baslik')}</h2>
    <button class="ikincil" onclick={() => durum.simSifirla()}>{t('sim.sifirla')}</button>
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
          <label class="ad" for="oy-{p.id}"><i style:background={p.renk}></i>{p.kisa}</label>
          <input
            id="oy-{p.id}"
            class="surgu"
            type="range"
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
            type="number"
            min="0"
            max="60"
            step="0.1"
            inputmode="decimal"
            aria-label={`${p.ad} ${t('partiler.oy')}`}
            value={v}
            onchange={(e) => oyAyarla(p.id, +(e.currentTarget as HTMLInputElement).value)}
          />
          {#if !kalan}
            <select
              aria-label={`${p.ad}: ${t('sim.ittifaklar')}`}
              value={ittifakId(p.id)}
              onchange={(e) => {
                const val = (e.currentTarget as HTMLSelectElement).value
                durum.ittifakAta(p.id, val === '' ? null : val)
              }}
            >
              <option value="">{t('sim.ittifaksiz')}</option>
              {#each durum.sim.ittifaklar as i (i.id)}
                <option value={i.id}>{i.ad.replace(/ İttifakı$/, '')}</option>
              {/each}
              <option value="__yeni">+ {t('sim.yeniIttifak')}</option>
            </select>
          {:else}
            <span></span>
          {/if}
        </li>
      {/each}
    </ul>
    <p class="toplam" class:uyari={Math.abs(toplam - 100) > 0.05}>
      {t('sim.toplam', { t: ceviri.sayi(toplam, 1) })}
    </p>
  </fieldset>

  <fieldset class="baraj">
    <legend>{t('sim.baraj')}</legend>
    <div class="baraj-satir">
      <input
        type="range"
        class="surgu"
        min="0"
        max="10"
        step="0.5"
        value={durum.sim.baraj}
        aria-label={t('sim.baraj')}
        style:--dolu={`${(durum.sim.baraj / 10) * 100}%`}
        style:--renk="var(--murekkep)"
        oninput={(e) => (durum.sim.baraj = +(e.currentTarget as HTMLInputElement).value)}
      />
      <output>{t('sim.barajDeger', { b: ceviri.sayi(durum.sim.baraj, durum.sim.baraj % 1 ? 1 : 0) })}</output>
    </div>
  </fieldset>

  <label class="anahtar">
    <input type="checkbox" bind:checked={durum.sim.sapma} />
    <span class="dugme" aria-hidden="true"></span>
    <span>
      <b>{t('sim.sapma')}</b>
      <small>{t('sim.sapmaAciklama')}</small>
    </span>
  </label>
</section>

<style>
  .sim {
    display: grid;
    gap: 14px;
  }

  .ust {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }

  .ikincil {
    height: 40px;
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
    display: grid;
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

  .satirlar {
    list-style: none;
    margin: 4px 0 0;
    padding: 0;
    display: grid;
  }

  .satirlar li {
    display: grid;
    grid-template-columns: 76px 1fr 64px 108px;
    gap: 10px;
    align-items: center;
    min-height: 48px;
    border-bottom: 1px solid var(--cizgi);
  }

  .ad {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 650;
    font-size: var(--t-15);
    white-space: nowrap;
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

  .sayi {
    width: 100%;
    height: 40px;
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
    height: 40px;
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
    font-size: var(--t-13);
    color: var(--ikincil);
    text-align: right;
  }

  .toplam.uyari {
    color: var(--uyari);
    font-weight: 650;
  }

  .baraj-satir {
    display: grid;
    grid-template-columns: 1fr 56px;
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

  @media (max-width: 420px) {
    .satirlar li {
      grid-template-columns: 64px 1fr 58px 92px;
      gap: 8px;
    }
  }
</style>
