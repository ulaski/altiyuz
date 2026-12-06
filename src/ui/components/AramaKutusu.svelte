<script lang="ts">
  /**
   * Seçim bölgesi arama kutusu (ARIA combobox). Her harfte eşleşen il ve seçim bölgeleri
   * listelenir; Türkçe karakterlerden bağımsız arar ("istanbul" → İstanbul I/II/III).
   * Ok tuşları ve Enter ile seçilir, Esc kapatır.
   */
  import { t } from '../../lib/i18n.svelte'

  interface Secenek {
    i: number
    ad: string
    ilAd: string
    sandalye: number
  }

  let {
    secenekler,
    secili = null,
    onsec,
  }: {
    secenekler: Secenek[]
    secili?: number | null
    onsec: (i: number | null) => void
  } = $props()

  let sorgu = $state('')
  let acik = $state(false)
  let etkin = $state(0)
  let girdi: HTMLInputElement

  const KIMLIK = 'bolge-arama'

  function sade(s: string): string {
    return s
      .toLocaleLowerCase('tr')
      .replace(/[çğıöşüâîû]/g, (c) => ({ ç: 'c', ğ: 'g', ı: 'i', ö: 'o', ş: 's', ü: 'u', â: 'a', î: 'i', û: 'u' })[c] ?? c)
      .replace(/i̇/g, 'i')
      .trim()
  }

  const dizin = $derived(secenekler.map((s) => ({ ...s, anahtar: sade(s.ad), il: sade(s.ilAd) })))

  const sonuclar = $derived.by(() => {
    const q = sade(sorgu)
    if (!q) return []
    const bas: typeof dizin = []
    const ic: typeof dizin = []
    for (const s of dizin) {
      if (s.anahtar.startsWith(q) || s.il.startsWith(q)) bas.push(s)
      else if (s.anahtar.includes(q)) ic.push(s)
    }
    const sirala = (a: Secenek, b: Secenek) => a.ad.localeCompare(b.ad, 'tr')
    return [...bas.sort(sirala), ...ic.sort(sirala)].slice(0, 8)
  })

  // Dışarıdan seçim değişince kutuda adı göster
  $effect(() => {
    const s = secili
    if (s === null) sorgu = ''
    else if (document.activeElement !== girdi) sorgu = secenekler.find((x) => x.i === s)?.ad ?? ''
  })

  function sec(s: Secenek) {
    sorgu = s.ad
    acik = false
    onsec(s.i)
    girdi.blur()
  }

  function temizle() {
    sorgu = ''
    acik = false
    onsec(null)
    girdi.focus()
  }

  function tus(e: KeyboardEvent) {
    if (e.key === 'ArrowDown') {
      e.preventDefault()
      acik = true
      etkin = Math.min(sonuclar.length - 1, etkin + 1)
    } else if (e.key === 'ArrowUp') {
      e.preventDefault()
      etkin = Math.max(0, etkin - 1)
    } else if (e.key === 'Enter') {
      if (acik && sonuclar[etkin]) {
        e.preventDefault()
        sec(sonuclar[etkin])
      }
    } else if (e.key === 'Escape') {
      if (acik) {
        e.stopPropagation()
        acik = false
      }
    }
  }

  /** Eşleşen kısmı vurgula */
  function parcala(ad: string): [string, string, string] {
    const q = sade(sorgu)
    const a = sade(ad)
    const k = a.indexOf(q)
    if (!q || k < 0) return [ad, '', '']
    return [ad.slice(0, k), ad.slice(k, k + q.length), ad.slice(k + q.length)]
  }
</script>

<div class="arama">
  <label for={KIMLIK} class="gorunmez">{t('harita.ara')}</label>
  <svg class="buyutec" viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
    <circle cx="9" cy="9" r="5.5" fill="none" stroke="currentColor" stroke-width="1.7" />
    <path d="M13.2 13.2L17 17" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
  </svg>
  <input
    bind:this={girdi}
    id={KIMLIK}
    type="text"
    role="combobox"
    enterkeyhint="search"
    autocomplete="off"
    spellcheck="false"
    aria-autocomplete="list"
    aria-expanded={acik && sonuclar.length > 0}
    aria-controls="{KIMLIK}-liste"
    aria-activedescendant={acik && sonuclar[etkin] ? `${KIMLIK}-${sonuclar[etkin].i}` : undefined}
    placeholder={t('harita.araPlaceholder')}
    bind:value={sorgu}
    oninput={() => {
      acik = true
      etkin = 0
    }}
    onfocus={(e) => {
      ;(e.currentTarget as HTMLInputElement).select()
      if (sorgu) acik = true
    }}
    onblur={() => setTimeout(() => (acik = false), 120)}
    onkeydown={tus}
  />
  {#if sorgu}
    <button class="temizle" onclick={temizle} aria-label={t('harita.araTemizle')}>
      <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true"
        ><path d="M5 5l10 10M15 5L5 15" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" /></svg
      >
    </button>
  {/if}
  {#if acik && sorgu}
    <ul id="{KIMLIK}-liste" role="listbox" class="liste">
      {#each sonuclar as s, k (s.i)}
        {@const [a, b, c] = parcala(s.ad)}
        <li
          id="{KIMLIK}-{s.i}"
          role="option"
          aria-selected={k === etkin}
          class:etkin={k === etkin}
          onpointerdown={(e) => {
            e.preventDefault()
            sec(s)
          }}
          onpointermove={() => (etkin = k)}
        >
          <span class="ad">{a}<mark>{b}</mark>{c}</span>
          <span class="sandalye">{t('bolge.sandalye', { s: s.sandalye })}</span>
        </li>
      {:else}
        <li class="bos" role="option" aria-selected="false" aria-disabled="true">{t('harita.araBos')}</li>
      {/each}
    </ul>
  {/if}
</div>

<style>
  .arama {
    position: relative;
    width: min(100%, 320px);
  }

  .buyutec {
    position: absolute;
    left: 12px;
    top: 13px;
    color: var(--ikincil);
    pointer-events: none;
  }

  input {
    width: 100%;
    height: 44px;
    padding: 0 40px 0 38px;
    border: 1px solid var(--cizgi-guclu);
    border-radius: var(--r-m);
    background: var(--yuzey);
    font-size: var(--t-15);
  }

  input::placeholder {
    color: var(--soluk);
  }

  input:focus {
    border-color: var(--murekkep);
    outline: none;
    box-shadow: 0 0 0 3px color-mix(in srgb, var(--odak) 30%, transparent);
  }

  .temizle {
    position: absolute;
    right: 2px;
    top: 0;
    width: 44px;
    height: 44px;
    display: grid;
    place-items: center;
    border: 0;
    background: none;
    color: var(--ikincil);
    border-radius: var(--r-m);
  }

  .temizle:hover {
    color: var(--murekkep);
  }

  .liste {
    position: absolute;
    z-index: 15;
    left: 0;
    right: 0;
    top: calc(100% + 6px);
    margin: 0;
    padding: 4px;
    list-style: none;
    background: var(--yuzey);
    border: 1px solid var(--cizgi-guclu);
    border-radius: var(--r-m);
    box-shadow: var(--golge);
    max-height: 360px;
    overflow: auto;
    animation: ac 160ms var(--ease);
  }

  @keyframes ac {
    from {
      opacity: 0;
      transform: translateY(-4px);
    }
  }

  li {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    min-height: 44px;
    padding: 0 10px;
    border-radius: 8px;
    cursor: pointer;
    font-size: var(--t-15);
  }

  li.etkin {
    background: var(--yuzey-2);
  }

  mark {
    background: none;
    color: inherit;
    font-weight: 750;
  }

  .sandalye {
    font-size: var(--t-12);
    color: var(--ikincil);
    white-space: nowrap;
  }

  .bos {
    color: var(--ikincil);
    cursor: default;
  }
</style>
