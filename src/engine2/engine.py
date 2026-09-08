"""Local-only Engine 2 SPI with fail-closed audit, idempotency, and replay."""

from threading import RLock
from typing import Callable, Dict, Tuple

from .canonical import sha256_digest
from .messages import (
    AuditEvent,
    EngineResponse,
    EngineRetrievalRequest,
    EngineRetrievalResult,
    ErrorResponse,
    ReplayRecord,
    ReplayRequest,
    ReplayResult,
)
from .stores import InMemoryAuditStore, InMemoryReplayStore

REGISTERED_ERROR_CODES = frozenset(
    {
        "PROTOCOL_OBJECT_INVALID",
        "PROTOCOL_OBJECT_UNTRUSTED",
        "CREDENTIAL_EXPIRED",
        "CREDENTIAL_REVOKED",
        "EVIDENCE_DIGEST_MISMATCH",
        "REPLAY_DEPENDENCY_MISSING",
        "IDEMPOTENCY_CONFLICT",
        "OBSERVER_RESULT_MUTATION_DETECTED",
        "AUDIT_PERSISTENCE_FAILED",
    }
)


class ProtocolError(Exception):
    def __init__(self, code: str, message: str, *, retryable: bool = False, retry_preconditions: str = "NONE"):
        if code not in REGISTERED_ERROR_CODES:
            raise ValueError(f"unregistered Engine 2 error code: {code}")
        super().__init__(message)
        self.code = code
        self.retryable = retryable
        self.retry_preconditions = retry_preconditions


class OfflineEngine:
    """Execute the frozen Engine 2 contract without any network capability."""

    def __init__(
        self,
        handler: Callable[[EngineRetrievalRequest], Tuple[str, str, str]],
        *,
        audit_store: InMemoryAuditStore | None = None,
        replay_store: InMemoryReplayStore | None = None,
        evidence_manifest_sha256: str = "LOCAL_ONLY",
    ):
        self._handler = handler
        self._audit = audit_store or InMemoryAuditStore()
        self._replay = replay_store or InMemoryReplayStore()
        self._manifest_digest = evidence_manifest_sha256
        self._idempotency: Dict[str, Tuple[str, EngineResponse]] = {}
        self._lock = RLock()

    def retrieve(self, request: EngineRetrievalRequest) -> EngineResponse:
        try:
            request_digest = self._validate_request(request)
        except ProtocolError as exc:
            return self._error(request.request_id, exc)

        with self._lock:
            prior = self._idempotency.get(request.idempotency_key)
            if prior:
                if prior[0] != request_digest:
                    return self._error(
                        request.request_id,
                        ProtocolError("IDEMPOTENCY_CONFLICT", "idempotency key reused with different request"),
                    )
                return prior[1]

            try:
                decision, verification_status, hard_gate = self._handler(request)
                result = self._make_result(request, decision, verification_status, hard_gate)
            except ProtocolError as exc:
                return self._error(request.request_id, exc)
            except Exception:
                return self._error(
                    request.request_id,
                    ProtocolError("PROTOCOL_OBJECT_UNTRUSTED", "offline Engine handler rejected the request"),
                )

            event = AuditEvent(
                event_id=f"audit-{request.request_id}",
                request_id=request.request_id,
                event_type="ENGINE_RETRIEVAL",
                outcome=result.decision,
                original_event_ref="NONE",
                input_digest=request_digest,
                output_digest=result.result_digest,
            )
            record = ReplayRecord(event, result, self._manifest_digest)
            try:
                if self._audit is self._replay and hasattr(self._audit, "persist"):
                    self._audit.persist(record)
                else:
                    self._audit.append(event)
                    self._replay.put(record)
            except Exception:
                return self._error(
                    request.request_id,
                    ProtocolError(
                        "AUDIT_PERSISTENCE_FAILED",
                        "required audit persistence failed",
                        retryable=False,
                        retry_preconditions="RETRY_ONLY_WHEN_NO_EXTERNAL_SIDE_EFFECT_AND_IDEMPOTENCY_IS_PROVEN",
                    ),
                )
            self._idempotency[request.idempotency_key] = (request_digest, result)
            return result

    def verify_observer_projection(self, result: EngineRetrievalResult, projected_digest: str) -> ErrorResponse | None:
        if projected_digest == result.original_engine_result_digest:
            return None
        return self._error(
            result.request_id,
            ProtocolError("OBSERVER_RESULT_MUTATION_DETECTED", "Observer changed the Engine result"),
        )

    def replay(self, request: ReplayRequest) -> ReplayResult:
        record = self._replay.get(request.original_event_ref)
        if record is None:
            return self._replay_error(request.replay_id, "REPLAY_DEPENDENCY_MISSING")
        checks = (
            request.evidence_manifest_sha256 == record.evidence_manifest_sha256,
            request.expected_input_digest == record.audit_event.input_digest,
            request.expected_output_digest == record.audit_event.output_digest,
        )
        if not all(checks):
            difference = sha256_digest({"checks": list(checks), "replay_id": request.replay_id})
            return ReplayResult(request.replay_id, "FAIL_CLOSED", "EVIDENCE_DIGEST_MISMATCH", False, "NOT_AVAILABLE", difference)
        return ReplayResult(request.replay_id, "PASS", "NONE", True, record.result.result_digest, sha256_digest({"difference": "NONE"}))

    def _validate_request(self, request: EngineRetrievalRequest) -> str:
        if request.generation != "GEN2":
            raise ProtocolError("PROTOCOL_OBJECT_INVALID", "generation must be GEN2")
        descriptor = request.protocol_object.get("descriptor")
        if not isinstance(descriptor, str) or not descriptor:
            raise ProtocolError("PROTOCOL_OBJECT_INVALID", "descriptor is required")
        status = request.protocol_object.get("credential_status")
        if status == "EXPIRED":
            raise ProtocolError("CREDENTIAL_EXPIRED", "credential expired")
        if status == "REVOKED":
            raise ProtocolError("CREDENTIAL_REVOKED", "credential revoked")
        actual = sha256_digest(dict(request.protocol_object))
        if request.protocol_object_digest != actual:
            raise ProtocolError("EVIDENCE_DIGEST_MISMATCH", "protocol object digest mismatch")
        return sha256_digest(
            {
                "generation": request.generation,
                "protocol_object": dict(request.protocol_object),
                "protocol_object_digest": request.protocol_object_digest,
                "snapshot_binding": request.snapshot_binding.to_dict(),
            }
        )

    @staticmethod
    def _make_result(request, decision, verification_status, hard_gate):
        payload = {
            "request_id": request.request_id,
            "generation": "GEN2",
            "decision": decision,
            "verification_status": verification_status,
            "hard_gate": hard_gate,
        }
        digest = sha256_digest(payload)
        return EngineRetrievalResult(request.request_id, "GEN2", decision, verification_status, digest, hard_gate, digest)

    @staticmethod
    def _error(request_id: str, exc: ProtocolError) -> ErrorResponse:
        return ErrorResponse(request_id, exc.code, str(exc), exc.retryable, exc.retry_preconditions, f"corr-{request_id}")

    @staticmethod
    def _replay_error(replay_id: str, code: str) -> ReplayResult:
        return ReplayResult(replay_id, "FAIL_CLOSED", code, False, "NOT_AVAILABLE", sha256_digest({"error_code": code, "replay_id": replay_id}))
