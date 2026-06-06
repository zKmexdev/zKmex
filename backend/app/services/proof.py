"""
Verifiable work receipts — a hash commitment that a job ran with the claimed parameters.

receipt = H(job_id ‖ node_id ‖ spec ‖ result_digest ‖ nonce ‖ salt)

Lightweight and verifiable today; designed to drop into real zero-knowledge proof-of-compute later.
"""
from dataclasses import dataclass

from app.config import Config
from app.utils.helpers import sha256_hex, gen_nonce


@dataclass
class WorkReceipt:
    job_id: str
    node_id: str
    spec: str
    result_digest: str
    nonce: str
    receipt: str

    def to_dict(self) -> dict:
        return {
            "job_id": self.job_id, "node_id": self.node_id, "spec": self.spec,
            "result_digest": self.result_digest, "nonce": self.nonce, "receipt": self.receipt,
        }


class ProofEngine:
    def __init__(self, config: type = Config):
        self._salt = config.PROOF_SALT

    def _commit(self, job_id: str, node_id: str, spec: str, result_digest: str, nonce: str) -> str:
        return sha256_hex(f"{job_id}|{node_id}|{spec}|{result_digest}|{nonce}|{self._salt}")

    def issue(self, job_id: str, node_id: str, spec: str, result_digest: str) -> WorkReceipt:
        nonce = gen_nonce()
        receipt = self._commit(job_id, node_id, spec, result_digest, nonce)
        return WorkReceipt(job_id=job_id, node_id=node_id, spec=spec,
                           result_digest=result_digest, nonce=nonce, receipt=receipt)

    def verify(self, r: WorkReceipt) -> bool:
        expected = self._commit(r.job_id, r.node_id, r.spec, r.result_digest, r.nonce)
        return expected == r.receipt
