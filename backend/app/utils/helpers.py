import hashlib, secrets, uuid
from datetime import datetime, timezone


def utcnow() -> datetime:
    return datetime.now(tz=timezone.utc)

def utcnow_iso() -> str:
    return utcnow().isoformat()

def new_id() -> str:
    return str(uuid.uuid4())

def short_id(full_id: str) -> str:
    return full_id[:8] if len(full_id) >= 8 else full_id

def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))

def safe_div(num: float, den: float, default: float = 0.0) -> float:
    return default if den == 0 else num / den

def sha256_hex(data: str) -> str:
    return hashlib.sha256(data.encode()).hexdigest()

def gen_nonce() -> str:
    return secrets.token_hex(16)

def format_sol(value: float, decimals: int = 6) -> str:
    return f"◎{value:.{decimals}f}"

def trim_context(text: str, max_tokens: int = 4000) -> str:
    max_chars = max_tokens * 4
    return text if len(text) <= max_chars else text[:max_chars] + "\n...[truncated]"
