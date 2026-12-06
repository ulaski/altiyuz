<script lang="ts">
  /** Üst çubuk: ürün adı, mod seçimi, dil ve paylaş. */
  import { olay } from '../../lib/analitik'
  import { durum, type Mod } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
  import { tema } from '../../lib/tema.svelte'

  let bildirim = $state('')
  let zaman: ReturnType<typeof setTimeout> | undefined

  function goster(metin: string) {
    bildirim = metin
    clearTimeout(zaman)
    zaman = setTimeout(() => (bildirim = ''), 2200)
  }

  /** Clipboard API yoksa ya da reddederse (güvenli olmayan bağlam, izin) eski yöntemle kopyala */
  function yedekKopyala(metin: string): boolean {
    const alan = document.createElement('textarea')
    alan.value = metin
    alan.setAttribute('readonly', '')
    alan.style.position = 'fixed'
    alan.style.opacity = '0'
    document.body.appendChild(alan)
    alan.select()
    let tamam = false
    try {
      tamam = document.execCommand('copy')
    } catch {
      tamam = false
    }
    alan.remove()
    return tamam
  }

  async function paylas() {
    const url = durum.mod === 'simulasyon' ? durum.paylasimLinki() : durum.projeksiyonLinki()
    const say = (yontem: 'menu' | 'iptal' | 'kopya' | 'elle') => olay('paylas', { mod: durum.mod, yontem })
    if (navigator.share && matchMedia('(pointer: coarse)').matches) {
      try {
        await navigator.share({ title: t('urun.baslik'), url })
        say('menu')
        return
      } catch (e) {
        // Kullanıcı paylaşım menüsünü kapattıysa bir şey yapma; başka hatada kopyalamaya geç
        if (e instanceof DOMException && e.name === 'AbortError') return say('iptal')
      }
    }
    try {
      await navigator.clipboard.writeText(url)
      goster(t('paylas.kopyalandi'))
      say('kopya')
    } catch {
      if (yedekKopyala(url)) {
        goster(t('paylas.kopyalandi'))
        say('kopya')
      } else {
        window.prompt(t('paylas.elle'), url)
        say('elle')
      }
    }
  }

  const modlar: { id: Mod; anahtar: 'mod.projeksiyon' | 'mod.simulasyon' }[] = [
    { id: 'projeksiyon', anahtar: 'mod.projeksiyon' },
    { id: 'simulasyon', anahtar: 'mod.simulasyon' },
  ]
</script>

<header class="ust">
  <div class="satir">
    <a class="marka" href="./" aria-label="Altıyüz">
      <svg viewBox="0 0 28 16" width="28" height="16" aria-hidden="true">
        <path d="M2 15a12 12 0 0 1 24 0" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" />
        <path d="M8 15a6 6 0 0 1 12 0" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" opacity=".45" />
      </svg>
      <span>Altıyüz</span>
    </a>
    <div class="araclar">
      <button class="metin ikon" onclick={() => tema.degistir()} aria-label={tema.koyu ? t('tema.acik') : t('tema.koyu')} title={tema.koyu ? t('tema.acik') : t('tema.koyu')}>
        {#if tema.koyu}
          <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
            <circle cx="10" cy="10" r="3.6" fill="none" stroke="currentColor" stroke-width="1.7" />
            <path d="M10 1.8v2M10 16.2v2M1.8 10h2M16.2 10h2M4.2 4.2l1.4 1.4M14.4 14.4l1.4 1.4M4.2 15.8l1.4-1.4M14.4 5.6l1.4-1.4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" />
          </svg>
        {:else}
          <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
            <path d="M16.5 12.3A7 7 0 0 1 7.7 3.5a7 7 0 1 0 8.8 8.8z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" />
          </svg>
        {/if}
      </button>
      <button class="metin" onclick={() => (ceviri.dil = ceviri.dil === 'tr' ? 'en' : 'tr')} lang={ceviri.dil === 'tr' ? 'en' : 'tr'}>
        {t('dil.degistir')}
      </button>
      <button class="paylas" onclick={paylas}>
        <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true">
          <path d="M10 13V3M6 7l4-4 4 4M4 11v5h12v-5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
        {t('paylas')}
      </button>
    </div>
  </div>
  <div class="modlar" role="group" aria-label="Mod">
    {#each modlar as m (m.id)}
      <button aria-pressed={durum.mod === m.id} onclick={() => (durum.mod = m.id)} data-umami-event="mod" data-umami-event-mod={m.id}>{t(m.anahtar)}</button>
    {/each}
  </div>
</header>
<!-- Başlığın dışında: başlıktaki backdrop-filter, position: fixed çocukları ekrana değil başlığa göre yerleştirir -->
<p class="bildirim" class:acik={bildirim} role="status">{bildirim}</p>

<style>
  .ust {
    position: relative;
    z-index: 20;
    background: color-mix(in srgb, var(--zemin) 92%, transparent);
    backdrop-filter: saturate(1.4) blur(12px);
    border-bottom: 1px solid var(--cizgi);
    padding: 0 16px 10px;
    display: grid;
    gap: 8px;
  }

  .satir {
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 52px;
    max-width: 1280px;
    width: 100%;
    margin: 0 auto;
  }

  .marka {
    display: flex;
    align-items: center;
    gap: 8px;
    text-decoration: none;
    font-weight: 800;
    font-size: var(--t-20);
    letter-spacing: -0.03em;
  }

  .araclar {
    display: flex;
    gap: 6px;
  }

  .araclar button {
    height: 44px;
    padding: 0 12px;
    border-radius: var(--r-m);
    font-size: var(--t-13);
    font-weight: 650;
    display: flex;
    align-items: center;
    gap: 6px;
  }

  .metin {
    border: 0;
    background: none;
    color: var(--ikincil);
  }

  .metin:hover {
    color: var(--murekkep);
    background: var(--yuzey-2);
  }

  .paylas {
    border: 0;
    background: var(--murekkep);
    color: var(--zemin);
  }

  .paylas:hover {
    background: color-mix(in srgb, var(--murekkep) 85%, var(--zemin));
  }

  .ikon {
    width: 44px;
    justify-content: center;
    padding: 0 !important;
  }

  .modlar {
    display: grid;
    grid-template-columns: 1fr 1fr;
    max-width: 1280px;
    width: 100%;
    margin: 0 auto;
    padding: 3px;
    background: var(--yuzey-2);
    border-radius: 12px;
  }

  @media (min-width: 720px) {
    .ust {
      position: sticky;
      top: 0;
      grid-template-columns: 1fr auto 1fr;
      align-items: center;
      padding: 0 24px;
      height: 64px;
    }

    .satir {
      display: contents;
    }

    .marka {
      grid-column: 1;
      grid-row: 1;
    }

    .modlar {
      grid-column: 2;
      grid-row: 1;
      width: 380px;
      margin: 0;
    }

    .araclar {
      grid-column: 3;
      grid-row: 1;
      justify-self: end;
    }
  }

  .modlar button {
    height: 44px;
    border: 0;
    border-radius: 9px;
    background: none;
    font-size: var(--t-15);
    font-weight: 600;
    color: var(--ikincil);
    transition:
      background 200ms var(--ease),
      color 200ms var(--ease);
  }

  .modlar button[aria-pressed='true'] {
    background: var(--secili);
    color: var(--murekkep);
    box-shadow: var(--golge);
  }

  .bildirim {
    position: fixed;
    z-index: 50;
    margin: 0;
    pointer-events: none;
    opacity: 0;
    transition: opacity 160ms ease;
    left: 50%;
    bottom: 84px;
    transform: translateX(-50%);
    background: var(--murekkep);
    color: var(--zemin);
    padding: 10px 16px;
    border-radius: var(--r-m);
    font-size: var(--t-13);
    font-weight: 600;
    box-shadow: var(--golge);
  }
  .bildirim.acik {
    opacity: 1;
  }
</style>
