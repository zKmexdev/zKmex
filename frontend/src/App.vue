<template>
  <div id="zkmex">
    <nav class="navbar">
      <div class="brand">
        <span class="logo">⚡</span>
        <span class="brand-name">zKmex</span>
        <span class="brand-sub">GPU Compute & Mining · Solana</span>
      </div>
      <div class="nav-links">
        <router-link to="/">Market</router-link>
        <router-link to="/rent">Rent</router-link>
        <router-link to="/provide">Provide</router-link>
      </div>
      <div class="status">
        <span class="dot" :class="online ? 'ok' : 'err'"></span>
        <span>{{ online ? "Online" : "Offline" }}</span>
      </div>
    </nav>
    <main class="main"><router-view /></main>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import axios from "axios";
const online = ref(false);
onMounted(async () => {
  try { await axios.get("/health"); online.value = true; } catch { online.value = false; }
});
</script>

<style>
:root {
  --bg: #08090d;
  --surface: #0f1117;
  --border: #1b1f29;
  --accent: #facc15;
  --accent2: #38bdf8;
  --good: #34d399;
  --bad: #f43f5e;
  --text: #e9edf3;
  --muted: #4c5563;
  --font: "JetBrains Mono", "Cascadia Code", monospace;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: var(--bg); color: var(--text); font-family: var(--font); font-size: 13px; line-height: 1.6; }
#zkmex { min-height: 100vh; display: flex; flex-direction: column; }
.navbar { display: flex; align-items: center; gap: 24px; padding: 12px 24px; background: var(--surface); border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 100; }
.brand { display: flex; align-items: center; gap: 8px; }
.logo { font-size: 16px; }
.brand-name { font-size: 16px; font-weight: 700; color: var(--accent); }
.brand-sub { font-size: 11px; color: var(--muted); border-left: 1px solid var(--border); padding-left: 10px; }
.nav-links { display: flex; gap: 16px; margin-left: auto; }
.nav-links a { color: var(--muted); text-decoration: none; font-size: 12px; transition: color 0.2s; }
.nav-links a:hover, .nav-links a.router-link-active { color: var(--accent); }
.status { display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--muted); }
.dot { width: 7px; height: 7px; border-radius: 50%; }
.dot.ok { background: var(--good); } .dot.err { background: var(--bad); }
.main { flex: 1; padding: 24px; max-width: 1400px; width: 100%; margin: 0 auto; }
</style>
