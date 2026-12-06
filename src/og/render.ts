/** og.mjs için sunucu tarafı çizim: kartı HTML'e çevirir (CSS head'e gömülü). */
import { render } from 'svelte/server'
import OgKart from './OgKart.svelte'

export function kartCiz(props: Record<string, unknown>): { head: string; body: string } {
  return render(OgKart, { props: props as never })
}
