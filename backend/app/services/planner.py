"""
Payment agent — turns a plain-language compute request into a concrete spec + SOL cost estimate.
"""
from dataclasses import dataclass
from typing import Optional
import httpx

from app.config import Config
from app.services.job_engine import JobEngine
from app.utils.logger import get_logger
from app.utils.retry import retry
from app.utils.rate_limiter import llm_limiter
from app.utils.helpers import trim_context

logger = get_logger(__name__)

SYSTEM_PROMPT = """You are zKmex's payment agent. Convert a plain-language GPU compute request into
a concrete job spec for a decentralized compute market.

Tiers: consumer (RTX 4090, light inference/small fine-tunes), pro (A100, training/large batches),
datacenter (H100, frontier training/low-latency serve).

Respond ONLY in this JSON format:
{
  "gpu_tier": "consumer|pro|datacenter",
  "gpu_hours": <number>,
  "reason": "<one sentence on why this tier and duration>"
}"""


@dataclass
class JobPlan:
    gpu_tier: str
    gpu_hours: float
    reason: str
    raw: str


class PaymentAgent:
    def __init__(self, engine: Optional[JobEngine] = None, config: type = Config):
        self._engine = engine or JobEngine(config=config)
        self._api_key = config.LLM_API_KEY
        self._base_url = config.LLM_BASE_URL.rstrip("/")
        self._model = config.LLM_MODEL_NAME
        self._http = httpx.Client(timeout=30.0)

    def close(self) -> None:
        self._http.close()

    @retry(max_attempts=3, delay=2.0)
    def plan(self, prompt: str) -> dict:
        llm_limiter.acquire()
        user_msg = f"Request:\n{trim_context(prompt)}"
        is_anthropic = "anthropic" in self._base_url
        if is_anthropic:
            payload = {"model": self._model, "max_tokens": 300, "system": SYSTEM_PROMPT,
                       "messages": [{"role": "user", "content": user_msg}]}
            headers = {"x-api-key": self._api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
            resp = self._http.post(f"{self._base_url}/messages", headers=headers, json=payload)
        else:
            payload = {"model": self._model, "max_tokens": 300,
                       "messages": [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_msg}]}
            headers = {"Authorization": f"Bearer {self._api_key}", "content-type": "application/json"}
            resp = self._http.post(f"{self._base_url}/chat/completions", headers=headers, json=payload)

        resp.raise_for_status()
        data = resp.json()
        raw = data["content"][0]["text"] if is_anthropic else data["choices"][0]["message"]["content"]
        plan = self._parse(raw)
        quote = self._engine.quote(plan.gpu_tier, plan.gpu_hours)
        return {"plan": {"gpu_tier": plan.gpu_tier, "gpu_hours": plan.gpu_hours, "reason": plan.reason},
                "quote": quote.to_dict()}

    def _parse(self, raw: str) -> JobPlan:
        import json
        try:
            start, end = raw.find("{"), raw.rfind("}") + 1
            p = json.loads(raw[start:end])
            tier = p.get("gpu_tier", "consumer")
            if tier not in ("consumer", "pro", "datacenter"):
                tier = "consumer"
            return JobPlan(gpu_tier=tier, gpu_hours=float(p.get("gpu_hours", 1.0)),
                           reason=p.get("reason", ""), raw=raw)
        except Exception as e:
            logger.warning(f"Plan parse failed: {e}")
            return JobPlan(gpu_tier="consumer", gpu_hours=1.0, reason=f"parse error: {e}", raw=raw)
