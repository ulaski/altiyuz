<script lang="ts">
  import { t } from '../../lib/i18n.svelte'
</script>

<footer class="yontem">
  <h2 class="bolum-baslik">{t('yontem.baslik')}</h2>
  <p>{t('yontem.metin')}</p>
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
