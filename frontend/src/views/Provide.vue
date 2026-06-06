<template>
  <div class="provide-view">
    <div class="page-header">
      <h1>Provide GPUs</h1>
      <p class="sub">Register your hardware. Earn from jobs, and mine when idle.</p>
    </div>

    <div class="grid-2">
      <div class="panel">
        <h2>Register node</h2>
        <input v-model="form.operator" class="inp" placeholder="Operator wallet" />
        <select v-model="form.gpu_tier" class="inp">
          <option value="consumer">consumer · RTX 4090</option>
          <option value="pro">pro · A100</option>
          <option value="datacenter">datacenter · H100</option>
        </select>
        <input v-model="form.count" class="inp" placeholder="GPU count" />
        <button class="btn-accent" @click="register" :disabled="busy">Register</button>
        <button class="btn" @click="mine">Accrue mining (1h)</button>
        <span v-if="msg" class="msg">{{ msg }}</span>
      </div>

      <div class="panel">
        <div class="panel-hdr"><h2>Network nodes</h2><button class="btn" @click="load">Refresh</button></div>
        <div v-if="nodes.length === 0" class="empty">No nodes yet.</div>
        <div v-for="n in nodes" :key="n.id" class="node-row">
          <span class="nr-op">{{ n.operator.slice(0,8) }}</span>
          <span class="nr-gpu">{{ n.count }}x {{ n.gpu_tier }}</span>
          <span class="nr-util">{{ (n.utilization*100).toFixed(0) }}% util</span>
          <span class="nr-earn accent">◎{{ n.total_earnings_sol.toFixed(6) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { registerNode, listNodes, accrueMining } from "@/api/index.js";

const form = ref({ operator: "", gpu_tier: "consumer", count: "1" });
const nodes = ref([]), busy = ref(false), msg = ref(null);

async function load() { try { nodes.value = (await listNodes()).data.nodes; } catch {} }
async function register() {
  if (!form.value.operator) { msg.value = "operator required"; return; }
  busy.value = true; msg.value = null;
  try { await registerNode({ operator: form.value.operator, gpu_tier: form.value.gpu_tier, count: parseInt(form.value.count) || 1 });
    msg.value = "✓ Registered"; await load(); }
  catch (e) { msg.value = e.response?.data?.error || e.message; }
  finally { busy.value = false; }
}
async function mine() {
  try { const r = await accrueMining(); msg.value = `⛏ Mined ◎${r.data.total_mined_sol} across ${r.data.idle_gpus} idle GPUs`; await load(); } catch {}
}
onMounted(load);
</script>

<style scoped>
.provide-view { display: flex; flex-direction: column; gap: 20px; }
.page-header h1 { font-size: 18px; color: var(--accent); }
.sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.panel { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 18px; display: flex; flex-direction: column; gap: 10px; }
.panel-hdr { display: flex; justify-content: space-between; align-items: center; }
.panel h2 { font-size: 14px; }
.inp { background: var(--bg); border: 1px solid var(--border); color: var(--text); font-family: var(--font); font-size: 12px; padding: 9px 12px; border-radius: 6px; }
.btn { background: var(--surface); border: 1px solid var(--border); color: var(--muted); padding: 8px 14px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; }
.btn-accent { background: var(--accent); border: none; color: #000; font-weight: 700; padding: 9px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; }
.btn-accent:disabled { opacity: 0.4; cursor: not-allowed; }
.msg { font-size: 11px; color: var(--good); }
.empty { color: var(--muted); text-align: center; padding: 20px 0; font-size: 12px; }
.node-row { display: flex; align-items: center; gap: 12px; font-size: 11px; padding: 6px 0; border-bottom: 1px solid var(--border); }
.nr-op { min-width: 70px; color: var(--muted); }
.nr-gpu { min-width: 110px; font-weight: 700; }
.nr-util { flex: 1; color: var(--accent2); }
.nr-earn { text-align: right; }
.accent { color: var(--accent); }
</style>
