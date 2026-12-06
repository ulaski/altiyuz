import { mount } from 'svelte'
import './app.css'
import App from './App.svelte'

// JavaScript çalıştırmayanlar için konan statik özet (index.html); uygulamada yeri yok
document.getElementById('statik')?.remove()

const app = mount(App, {
  target: document.getElementById('app')!,
})

export default app
