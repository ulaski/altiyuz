<script lang="ts">
  import { durum, PROJEKSIYON_TARIHI } from '../../lib/durum.svelte'
  import { ceviri, t } from '../../lib/i18n.svelte'
</script>

<footer class="yontem">
  <h2 class="bolum-baslik">{t('yontem.baslik')}</h2>
  <p>{t('yontem.metin')}</p>
  <p class="tarih">
    {t('ozet.tarih', { tarih: ceviri.tarih(PROJEKSIYON_TARIHI), tur: ceviri.sayi(durum.projeksiyon?.mc.tur ?? 5000) })}
  </p>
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
</style>
