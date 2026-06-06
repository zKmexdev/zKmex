<template>
  <div class="rent-view">
    <div class="page-header">
      <h1>Rent GPUs</h1>
      <p class="sub">Describe the job, or pick a tier. Pay in SOL, get a verifiable receipt.</p>
    </div>

    <div class="grid-2">
      <div class="panel">
        <div class="panel-hdr"><h2>Payment Agent</h2><span class="badge">AI</span></div>
        <textarea v-model="prompt" class="inp-area" rows="3" placeholder='e.g. "fine-tune a 7B model for about 4 hours"'></textarea>
        <button class="btn-accent" @click="doPlan" :disabled="planning">{{ planning ? "Planning..." : "Plan job" }}</button>
        <div v-if="plan" class="plan">
          <div class="pr"><span>Tier</span><span class="accent">{{ plan.plan.gpu_tier }}</span></div>
          <div class="pr"><span>GPU hours</span><span>{{ plan.plan.gpu_hours }}</span></div>
          <div class="pr"><span>Est. cost</span><span class="accent">◎{{ plan.quote.sol_cost.toFixed(6) }}</span></div>
          <div class="pr-reason">{{ plan.plan.reason }}</div>
        </div>
      </div>

      <div class="panel">
        <h2>Submit job</h2>
        <input v-model="form.renter" class="inp" placeholder="Your wallet" />
        <select v-model="form.gpu_tier" class="inp">
          <option value="consumer">consumer · RTX 4090</option>
          <option value="pro">pro · A100</option>
          <option value="datacenter">datacenter · H100</option>
        </select>
        <input v-model="form.gpu_hours" class="inp" placeholder="GPU hours" @input="quote" />
        <div v-if="q" class="quote">cost ≈ <b class="accent">◎{{ q.sol_cost.toFixed(6) }}</b> @ ${{ q.usd_per_hr.toFixed(2) }}/hr</div>
        <button class="btn-accent" @click="submit" :disabled="busy">{{ busy ? "Running..." : "Submit & pay" }}</button>
        <div v-if="result" class="result">
          <div class="rr"><span>Node</span><span>{{ result.node_id.slice(0,8) }}…</span></div>
          <div class="rr"><span>Cost</span><span class="accent">◎{{ result.cost_sol.toFixed(6) }}</span></div>
          <div class="rr"><span>Receipt</span><span class="mono">{{ result.receipt.receipt.slice(0,16) }}…</span></div>
          <div class="rr"><span>Verified</span><span class="good">✓ {{ verified }}</span></div>
        </div>
        <span v-if="err" class="err">{{ err }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { planJob, quoteJob, submitJob, verifyJob } from "@/api/index.js";

const prompt = ref(""), plan = ref(null), planning = ref(false);
const form = ref({ renter: "", gpu_tier: "pro", gpu_hours: "4" });
const q = ref(null), result = ref(null), verified = ref(""), busy = ref(false), err = ref(null);

async function doPlan() {
  if (!prompt.value) return;
  planning.value = true;
  try { plan.value = (await planJob(prompt.value)).data; } catch {} finally { planning.value = false; }
}
async function quote() {
  if (!form.value.gpu_hours) return;
  try { q.value = (await quoteJob({ gpu_tier: form.value.gpu_tier, gpu_hours: parseFloat(form.value.gpu_hours) })).data; } catch { q.value = null; }
}
async function submit() {
  if (!form.value.renter || !form.value.gpu_hours) { err.value = "wallet & hours required"; return; }
  busy.value = true; err.value = null;
  try {
    result.value = (await submitJob({ renter: form.value.renter, gpu_tier: form.value.gpu_tier, gpu_hours: parseFloat(form.value.gpu_hours) })).data;
    verified.value = (await verifyJob(result.value.id)).data.verified;
  } catch (e) { err.value = e.response?.data?.error || e.message; }
  finally { busy.value = false; }
}
</script>

<style scoped>
.rent-view { display: flex; flex-direction: column; gap: 20px; }
.page-header h1 { font-size: 18px; color: var(--accent); }
.sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.panel { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 18px; display: flex; flex-direction: column; gap: 10px; }
.panel-hdr { display: flex; align-items: center; gap: 8px; }
.panel h2 { font-size: 14px; }
.badge { font-size: 10px; padding: 2px 8px; border-radius: 4px; background: rgba(250,204,21,0.12); color: var(--accent); }
.inp, .inp-area { background: var(--bg); border: 1px solid var(--border); color: var(--text); font-family: var(--font); font-size: 12px; padding: 9px 12px; border-radius: 6px; }
.inp-area { resize: vertical; }
.btn-accent { background: var(--accent); border: none; color: #000; font-weight: 700; padding: 9px; border-radius: 6px; cursor: pointer; font-family: var(--font); font-size: 12px; }
.btn-accent:disabled { opacity: 0.4; cursor: not-allowed; }
.plan, .result, .quote { background: var(--bg); border: 1px solid var(--border); border-radius: 6px; padding: 12px; display: flex; flex-direction: column; gap: 5px; font-size: 12px; }
.pr, .rr { display: flex; justify-content: space-between; }
.pr-reason { font-size: 11px; color: var(--muted); border-top: 1px solid var(--border); padding-top: 6px; margin-top: 4px; }
.accent { color: var(--accent); } .good { color: var(--good); }
.mono { font-family: monospace; font-size: 11px; }
.err { color: var(--bad); font-size: 11px; }
</style>
