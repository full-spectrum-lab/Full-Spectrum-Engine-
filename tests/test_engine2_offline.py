import unittest

from src.engine2 import (
    EngineRetrievalRequest,
    ErrorResponse,
    InMemoryAuditStore,
    OfflineEngine,
    ReplayRequest,
    SnapshotBinding,
)
from src.engine2.canonical import sha256_digest


def handler(request):
    descriptor = request.protocol_object["descriptor"]
    if descriptor == "unknown-input":
        return "UNKNOWN", "UNKNOWN", "UNKNOWN"
    if descriptor == "blocked":
        return "DENY", "FIXTURE_EXPECTATION_ONLY", "FAIL"
    return "ALLOW", "FIXTURE_EXPECTATION_ONLY", "PASS"


class Engine2OfflineTests(unittest.TestCase):
    def setUp(self):
        self.binding = SnapshotBinding("e" * 40, "o" * 40, "k" * 40, "schema@commit", "snapshot")
        self.engine = OfflineEngine(handler, evidence_manifest_sha256="M" * 64)

    def request(self, descriptor="offline-fixture", *, request_id="req-001", key="idem-001", credential_status=None):
        obj = {"descriptor": descriptor}
        if credential_status:
            obj["credential_status"] = credential_status
        return EngineRetrievalRequest(request_id, key, "GEN2", obj, sha256_digest(obj), self.binding)

    def test_offline_success_is_audited_and_replayable(self):
        result = self.engine.retrieve(self.request())
        self.assertEqual((result.decision, result.hard_gate), ("ALLOW", "PASS"))
        request = self.request()
        semantic_digest = sha256_digest({"generation": request.generation, "protocol_object": dict(request.protocol_object), "protocol_object_digest": request.protocol_object_digest, "snapshot_binding": request.snapshot_binding.to_dict()})
        replay = self.engine.replay(ReplayRequest("replay-1", "audit-req-001", "M" * 64, semantic_digest, result.result_digest))
        self.assertEqual((replay.outcome, replay.bindings_verified), ("PASS", True))

    def test_unknown_and_hard_gate_are_preserved(self):
        unknown = self.engine.retrieve(self.request("unknown-input", request_id="req-u", key="idem-u"))
        blocked = self.engine.retrieve(self.request("blocked", request_id="req-b", key="idem-b"))
        self.assertEqual((unknown.decision, unknown.verification_status, unknown.hard_gate), ("UNKNOWN", "UNKNOWN", "UNKNOWN"))
        self.assertEqual((blocked.decision, blocked.hard_gate), ("DENY", "FAIL"))

    def test_invalid_descriptor_and_digest_fail_closed(self):
        obj = {"descriptor": None}
        invalid = EngineRetrievalRequest("req-i", "idem-i", "GEN2", obj, sha256_digest(obj), self.binding)
        mismatch = self.request(request_id="req-d", key="idem-d")
        mismatch = EngineRetrievalRequest(mismatch.request_id, mismatch.idempotency_key, mismatch.generation, mismatch.protocol_object, "BAD", mismatch.snapshot_binding)
        self.assertEqual(self.engine.retrieve(invalid).error_code, "PROTOCOL_OBJECT_INVALID")
        self.assertEqual(self.engine.retrieve(mismatch).error_code, "EVIDENCE_DIGEST_MISMATCH")

    def test_expired_and_revoked_credentials_are_rejected(self):
        expired = self.engine.retrieve(self.request(request_id="req-e", key="idem-e", credential_status="EXPIRED"))
        revoked = self.engine.retrieve(self.request(request_id="req-r", key="idem-r", credential_status="REVOKED"))
        self.assertEqual(expired.error_code, "CREDENTIAL_EXPIRED")
        self.assertEqual(revoked.error_code, "CREDENTIAL_REVOKED")

    def test_idempotency_reuses_result_and_rejects_conflict(self):
        first = self.engine.retrieve(self.request())
        again = self.engine.retrieve(self.request(request_id="req-retry"))
        conflict = self.engine.retrieve(self.request("blocked", request_id="req-conflict"))
        self.assertIs(first, again)
        self.assertEqual(conflict.error_code, "IDEMPOTENCY_CONFLICT")

    def test_observer_mutation_is_detected(self):
        result = self.engine.retrieve(self.request())
        self.assertIsNone(self.engine.verify_observer_projection(result, result.original_engine_result_digest))
        error = self.engine.verify_observer_projection(result, "DIFFERENT")
        self.assertEqual(error.error_code, "OBSERVER_RESULT_MUTATION_DETECTED")

    def test_audit_failure_is_not_retryable_and_exposes_no_success(self):
        engine = OfflineEngine(handler, audit_store=InMemoryAuditStore(fail_writes=True))
        response = engine.retrieve(self.request())
        self.assertIsInstance(response, ErrorResponse)
        self.assertEqual(response.error_code, "AUDIT_PERSISTENCE_FAILED")
        self.assertFalse(response.retryable)

    def test_replay_tamper_and_missing_dependency_fail_closed(self):
        result = self.engine.retrieve(self.request())
        request = self.request()
        semantic_digest = sha256_digest({"generation": request.generation, "protocol_object": dict(request.protocol_object), "protocol_object_digest": request.protocol_object_digest, "snapshot_binding": request.snapshot_binding.to_dict()})
        tampered = self.engine.replay(ReplayRequest("replay-t", "audit-req-001", "BAD", semantic_digest, result.result_digest))
        missing = self.engine.replay(ReplayRequest("replay-m", "missing", "M" * 64, "x", "y"))
        self.assertEqual((tampered.outcome, tampered.error_code), ("FAIL_CLOSED", "EVIDENCE_DIGEST_MISMATCH"))
        self.assertEqual(missing.error_code, "REPLAY_DEPENDENCY_MISSING")


if __name__ == "__main__":
    unittest.main()
