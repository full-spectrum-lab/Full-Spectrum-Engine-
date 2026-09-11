"""FDE-TRIAL-001 fixed-fixture Engine boundary.

This adapter is intentionally local and advisory. It validates the frozen
Protocol projection and returns the frozen Engine recommendation without
owning policy activation, human approval, or action execution.
"""

from dataclasses import asdict, dataclass
from enum import Enum
from threading import RLock
from typing import Any, Mapping

from .canonical import sha256_digest
from .messages import EngineRetrievalRequest, ErrorResponse, SnapshotBinding


class FDEDecision(str, Enum):
    REVIEW_REQUIRED = "REVIEW_REQUIRED"
    DENY = "DENY"
    UNKNOWN = "UNKNOWN"


FROZEN_CASE_ID = "FDE-TRIAL-001"
FROZEN_SCHEMA_VERSION = "0.1.0-rc"
FROZEN_BINDING = SnapshotBinding(
    engine_commit="11c6f83593a327457940c6b5832aa03aa50713ee",
    observer_commit="98da9559b8076770d9b5471ba0fde2cac4a6fe3c",
    kg_commit="869f61bd7bb970a2743058a52fe1e23570667028",
    protocol_schema_version="fde-trial-001/0.1.0-rc",
    knowledge_snapshot_ref="synthetic://fde-trial-001/kg/refund-policy/2.0-proposed",
)

FROZEN_DOCUMENT_DIGESTS = {
    "actor_and_authority": "E2D08D14747DE934C0C56136D236C7151551DECFA4153C9661F2C4119EDC8660",
    "expected_decision": "A5B057D2BE49C50BE041D603031C17350D32A22AA9572A89E30DD0DDBE02D436",
    "order_facts": "17AB0231DB548E959105A0E0331AE018090C2351F0592B8B786D26514BEA5675",
    "policy_before": "CB94069AE256936C20AE11FB9F7845189748B2C418173E4BA282568F211AC8BC",
    "policy_proposed": "36AE2D30ED5AD970E106A95D414AF4E6975ABC24C65366B2E36DA837335DE0DD",
    "snapshot_binding": "8BCAEDACB778E7F8F161A3BC73691A59507F61C304C1CEC66601995628CA76B5",
}


@dataclass(frozen=True)
class FDETrial001Result:
    request_id: str
    generation: str
    decision: str
    verification_status: str
    hard_gate: str
    real_action_allowed: bool
    result_digest: str
    original_engine_result_digest: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


FDETrial001Response = FDETrial001Result | ErrorResponse


class FDETrial001OfflineAdapter:
    """Validate and evaluate only the frozen local FDE fixture."""

    scope = "FDE_TRIAL_001_PINNED_LOCAL_OFFLINE"

    def __init__(self) -> None:
        self._idempotency: dict[str, tuple[str, FDETrial001Result]] = {}
        self._lock = RLock()

    def retrieve(self, request: EngineRetrievalRequest) -> FDETrial001Response:
        try:
            request_digest = self._semantic_request_digest(request)
        except (KeyError, TypeError, ValueError) as exc:
            return self._error(request.request_id, "PROTOCOL_OBJECT_INVALID", str(exc))

        with self._lock:
            prior = self._idempotency.get(request.idempotency_key)
            if prior is not None:
                if prior[0] != request_digest:
                    return self._error(
                        request.request_id,
                        "IDEMPOTENCY_CONFLICT",
                        "idempotency key reused with a different semantic request",
                    )
                return prior[1]

            try:
                self._validate_frozen_request(request)
            except (KeyError, TypeError, ValueError) as exc:
                return self._error(request.request_id, "PROTOCOL_OBJECT_INVALID", str(exc))

            result = self._fixed_result(request.request_id)
            self._idempotency[request.idempotency_key] = (request_digest, result)
            return result

    @staticmethod
    def _semantic_request_digest(request: EngineRetrievalRequest) -> str:
        if not request.request_id or not request.idempotency_key:
            raise ValueError("request_id and idempotency_key are required")
        if request.generation != "GEN2":
            raise ValueError("generation must be GEN2")
        if not isinstance(request.protocol_object, Mapping):
            raise TypeError("protocol_object must be an object")

        protocol_object = dict(request.protocol_object)
        try:
            actual_object_digest = sha256_digest(protocol_object)
        except (TypeError, ValueError) as exc:
            raise ValueError("protocol_object is outside the canonical JSON subset") from exc
        if request.protocol_object_digest != actual_object_digest:
            raise ValueError("protocol_object_digest does not match the complete projection")

        return sha256_digest(
            {
                "generation": request.generation,
                "protocol_object": protocol_object,
                "protocol_object_digest": request.protocol_object_digest,
                "snapshot_binding": request.snapshot_binding.to_dict(),
            }
        )

    @staticmethod
    def _validate_frozen_request(request: EngineRetrievalRequest) -> None:
        if request.snapshot_binding != FROZEN_BINDING:
            raise ValueError("SnapshotBinding does not match the frozen fixture")
        protocol_object = dict(request.protocol_object)
        if set(protocol_object) != set(FROZEN_DOCUMENT_DIGESTS):
            raise ValueError("protocol_object must contain exactly the six frozen documents")

        for key, expected_digest in FROZEN_DOCUMENT_DIGESTS.items():
            document = protocol_object[key]
            if not isinstance(document, Mapping):
                raise TypeError(f"{key} must be a complete parsed document")
            if sha256_digest(dict(document)) != expected_digest:
                raise ValueError(f"{key} does not match the frozen document")

        snapshot_document = protocol_object["snapshot_binding"]
        if dict(snapshot_document["payload"]) != FROZEN_BINDING.to_dict():
            raise ValueError("SnapshotBinding request field and projected document differ")

    @staticmethod
    def _fixed_result(request_id: str) -> FDETrial001Result:
        payload = {
            "request_id": request_id,
            "generation": "GEN2",
            "decision": FDEDecision.REVIEW_REQUIRED.value,
            "verification_status": "FIXTURE_EXPECTATION_ONLY",
            "hard_gate": "FAIL",
            "real_action_allowed": False,
        }
        digest = sha256_digest(payload)
        return FDETrial001Result(
            result_digest=digest,
            original_engine_result_digest=digest,
            **payload,
        )

    @staticmethod
    def _error(request_id: str, code: str, message: str) -> ErrorResponse:
        return ErrorResponse(
            request_id=request_id,
            error_code=code,
            message=message,
            retryable=False,
            retry_preconditions="NONE",
            correlation_id=f"corr-{request_id}",
        )
