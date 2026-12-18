import { createApp } from 'vue'
import App from './App.vue'
import DataVVue3 from '@kjgl77/datav-vue3'
import './styles/global.css'

const app = createApp(App)
app.use(DataVVue3)
app.mount('#app')