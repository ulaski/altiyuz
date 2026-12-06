<script lang="ts">
  import { durum, PROJEKSIYON_TARIHI } from '../../lib/durum.svelte'
  import { GUNCEL_SURUM } from '../../lib/gecmis'
  import { ceviri, t } from '../../lib/i18n.svelte'

  /** AGPL §13: ağ üzerinden kullanan herkes kaynak koda ulaşabilmeli */
  const KAYNAK_KODU = 'https://github.com/ulaski/altiyuz'
</script>

<footer class="yontem">
  <h2 class="bolum-baslik">{t('yontem.baslik')}</h2>
  <p>{t('yontem.metin')}</p>
  <p class="tarih">
    {t('ozet.tarih', { tarih: ceviri.tarih(PROJEKSIYON_TARIHI), tur: ceviri.sayi(durum.projeksiyon?.mc.tur ?? 5000) })}
  </p>
  <p class="tarih"><a href="#gecmis" data-umami-event="gecmis" data-umami-event-bolum="link">{t('yontem.surum', { surum: GUNCEL_SURUM.id })}</a></p>
  <p class="tarih"><a href={KAYNAK_KODU} rel="noopener" data-umami-event="dis-link" data-umami-event-hedef="kaynak-kodu">{t('yontem.kaynak')}</a> · {t('yontem.lisans')}</p>
</footer>

<style>
  .yontem {
    display: grid;
    gap: 6px;
  }

  p {
    font-size: var(--t-13);
    color: var(--ikincil);
    max-width: 72ch;
  }

  a {
    color: var(--murekkep);
    text-decoration: underline;
    text-underline-offset: 2px;
  }
</style>
