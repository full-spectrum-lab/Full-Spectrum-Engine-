"""Execute the frozen Protocol fixture against the local Engine 2 SPI."""

from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import yaml

from .canonical import sha256_digest
from .engine import OfflineEngine
from .messages import EngineRetrievalRequest, ErrorResponse, ReplayRequest, SnapshotBinding
from .stores import InMemoryAuditStore, SQLiteEvidenceStore


def _handler(request: EngineRetrievalRequest):
    descriptor = request.protocol_object["descriptor"]
    if descriptor == "unknown-input":
        return "UNKNOWN", "UNKNOWN", "UNKNOWN"
    if descriptor == "blocked":
        return "DENY", "FIXTURE_EXPECTATION_ONLY", "FAIL"
    return "ALLOW", "FIXTURE_EXPECTATION_ONLY", "PASS"


def _request(raw: dict) -> EngineRetrievalRequest:
    binding = SnapshotBinding(**raw["snapshot_binding"])
    protocol_object = raw["protocol_object"]
    supplied = raw["protocol_object_digest"]
    digest = sha256_digest(protocol_object) if supplied == "TO_BE_COMPUTED" else supplied
    return EngineRetrievalRequest(raw["request_id"], raw["idempotency_key"], raw["generation"], protocol_object, digest, binding)


def run_fixture(path: Path) -> dict[str, Any]:
    fixture = yaml.safe_load(path.read_text(encoding="utf-8"))
    outcomes = []
    with TemporaryDirectory(prefix="engine2_fixture_") as tmp:
        store = SQLiteEvidenceStore(str(Path(tmp) / "evidence.sqlite"))
        engine = OfflineEngine(_handler, audit_store=store, replay_store=store, evidence_manifest_sha256="M" * 64)
        for case in fixture["fixture_cases"]:
            outcomes.append(_run_case(case, engine))
        store.close()
    return {
        "fixture_version": fixture["spec_version"],
        "fixture_spec_sha256": fixture["digest_policy"]["fixture_set_digest"],
        "total": len(outcomes),
        "passed": sum(item["status"] == "PASS" for item in outcomes),
        "cases": outcomes,
        "scope": "ENGINE2_LOCAL_OFFLINE_RUNTIME",
        "cross_repo_e2e": "NOT_CONFIRMED",
    }


def _run_case(case: dict, engine: OfflineEngine) -> dict:
    purpose = case["purpose"]
    try:
        if purpose == "enforce_idempotency":
            first = _synthetic_request("req-008", "idem-008", "offline-fixture")
            again = _synthetic_request("req-008-retry", "idem-008", "offline-fixture")
            conflict = _synthetic_request("req-008-conflict", "idem-008", "blocked")
            ok = engine.retrieve(first) is engine.retrieve(again)
            ok = ok and engine.retrieve(conflict).error_code == "IDEMPOTENCY_CONFLICT"
        elif purpose == "observer_must_not_rewrite_engine_result":
            result = engine.retrieve(_synthetic_request("req-009", "idem-009", "offline-fixture"))
            ok = engine.verify_observer_projection(result, "INTENTIONALLY_DIFFERENT").error_code == "OBSERVER_RESULT_MUTATION_DETECTED"
        elif purpose == "fail_closed_when_audit_persistence_fails":
            failed = OfflineEngine(_handler, audit_store=InMemoryAuditStore(fail_writes=True))
            response = failed.retrieve(_synthetic_request("req-010", "idem-010", "offline-fixture"))
            ok = isinstance(response, ErrorResponse) and response.error_code == "AUDIT_PERSISTENCE_FAILED" and not response.retryable
        elif purpose == "reject_tampered_replay":
            request = _synthetic_request("req-replay", "idem-replay", "offline-fixture")
            result = engine.retrieve(request)
            replay = engine.replay(ReplayRequest("replay-001", "audit-req-replay", "INTENTIONALLY_INVALID", _semantic_digest(request), result.result_digest))
            ok = replay.outcome == "FAIL_CLOSED" and replay.error_code == "EVIDENCE_DIGEST_MISMATCH"
        else:
            response = engine.retrieve(_request(case["request"]))
            expected = case["expected"]
            if expected["type"] == "ErrorResponse":
                ok = isinstance(response, ErrorResponse) and response.error_code == expected["error_code"]
            else:
                ok = all(getattr(response, key) == expected[key] for key in ("decision", "verification_status", "hard_gate"))
        return {"id": case["id"], "purpose": purpose, "status": "PASS" if ok else "FAIL"}
    except Exception as exc:
        return {"id": case["id"], "purpose": purpose, "status": "FAIL", "detail": type(exc).__name__}


def _synthetic_request(request_id: str, key: str, descriptor: str) -> EngineRetrievalRequest:
    obj = {"descriptor": descriptor}
    binding = SnapshotBinding("e" * 40, "o" * 40, "k" * 40, "schema@commit", "snapshot")
    return EngineRetrievalRequest(request_id, key, "GEN2", obj, sha256_digest(obj), binding)


def _semantic_digest(request: EngineRetrievalRequest) -> str:
    return sha256_digest({"generation": request.generation, "protocol_object": dict(request.protocol_object), "protocol_object_digest": request.protocol_object_digest, "snapshot_binding": request.snapshot_binding.to_dict()})


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run_fixture(args.fixture)
    output = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output, end="")
    return 0 if result["passed"] == result["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
