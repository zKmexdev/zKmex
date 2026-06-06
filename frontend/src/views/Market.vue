<template>
  <div class="market-view">
    <div class="page-header">
      <div>
        <h1>Compute Market</h1>
        <p class="sub">Live GPU prices by tier and demand. Idle GPUs mine.</p>
      </div>
      <button class="btn" @click="load">Refresh</button>
    </div>

    <div v-if="market" class="meta">
      <span>SOL ${{ market.sol_price_usd?.toFixed(2) }}</span>
      <span>mining yield ◎{{ market.mining_yield_per_gpu_hr }}/gpu-hr</span>
    </div>

    <div class="tier-grid" v-if="market">
      <div v-for="t in market.tiers" :key="t.tier" class="tier-card">
        <div class="tc-head">
          <span class="tc-name">{{ t.tier }}</span>
          <span class="tc-gpu">{{ t.gpu }}</span>
        </div>
        <div class="tc-price">${{ t.usd_per_hr.toFixed(2) }}<span class="tc-unit">/gpu-hr</span></div>
        <div class="tc-sol">◎{{ t.sol_per_hr.toFixed(6) }}/hr</div>
        <div class="tc-util">
          <span class="ul">utilization</span>
          <div class="ubar"><div class="ufill" :style="{ width: (t.utilization*100)+'%' }"></div></div>
          <span class="uv">{{ (t.utilization*100).toFixed(0) }}%</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getMarket } from "@/api/index.js";
const market = ref(null);
async function load() { try { market.value = (await getMarket()).data; } catch {} }
onMounted(load);
</script>

<style scoped>
.market-view { display: flex; flex-direction: column; gap: 16px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; }
.page-header h1 { font-size: 18px; color: var(--accent); }
.sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
.btn { background: var(--surface); border: 1px solid var(--border); color: var(--muted); padding: 7px 14px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; }
.meta { display: flex; gap: 18px; font-size: 11px; color: var(--muted); }
.tier-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; }
.tier-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 18px; display: flex; flex-direction: column; gap: 8px; }
.tc-head { display: flex; justify-content: space-between; align-items: center; }
.tc-name { font-size: 14px; font-weight: 700; color: var(--accent); text-transform: capitalize; }
.tc-gpu { font-size: 11px; color: var(--muted); }
.tc-price { font-size: 26px; font-weight: 700; }
.tc-unit { font-size: 12px; color: var(--muted); font-weight: 400; }
.tc-sol { font-size: 12px; color: var(--accent2); }
.tc-util { display: flex; align-items: center; gap: 8px; margin-top: 6px; }
.ul { font-size: 10px; color: var(--muted); text-transform: uppercase; min-width: 70px; }
.ubar { flex: 1; height: 5px; background: var(--border); border-radius: 3px; overflow: hidden; }
.ufill { height: 100%; background: var(--accent); }
.uv { font-size: 11px; min-width: 32px; text-align: right; }
</style>
