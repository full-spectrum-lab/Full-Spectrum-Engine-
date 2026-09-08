"""Immutable messages for the Engine 2 offline SPI."""

from dataclasses import asdict, dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class SnapshotBinding:
    engine_commit: str
    observer_commit: str
    kg_commit: str
    protocol_schema_version: str
    knowledge_snapshot_ref: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class EngineRetrievalRequest:
    request_id: str
    idempotency_key: str
    generation: str
    protocol_object: Mapping[str, Any]
    protocol_object_digest: str
    snapshot_binding: SnapshotBinding

    def to_dict(self) -> dict:
        value = asdict(self)
        value["protocol_object"] = dict(self.protocol_object)
        return value


@dataclass(frozen=True)
class EngineRetrievalResult:
    request_id: str
    generation: str
    decision: str
    verification_status: str
    result_digest: str
    hard_gate: str
    original_engine_result_digest: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class ErrorResponse:
    request_id: str
    error_code: str
    message: str
    retryable: bool
    retry_preconditions: str
    correlation_id: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class AuditEvent:
    event_id: str
    request_id: str
    event_type: str
    outcome: str
    original_event_ref: str
    input_digest: str
    output_digest: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class ReplayRequest:
    replay_id: str
    original_event_ref: str
    evidence_manifest_sha256: str
    expected_input_digest: str
    expected_output_digest: str


@dataclass(frozen=True)
class ReplayResult:
    replay_id: str
    outcome: str
    error_code: str
    bindings_verified: bool
    output_digest: str
    difference_digest: str


@dataclass(frozen=True)
class ReplayRecord:
    audit_event: AuditEvent
    result: EngineRetrievalResult
    evidence_manifest_sha256: str


EngineResponse = EngineRetrievalResult | ErrorResponse
