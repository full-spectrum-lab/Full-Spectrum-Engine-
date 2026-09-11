import copy
import json
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path

from src.engine2 import (
    EngineRetrievalRequest,
    ErrorResponse,
    FDEDecision,
    FDETrial001OfflineAdapter,
    FDETrial001Result,
    SnapshotBinding,
)
from src.engine2.canonical import sha256_digest
from src.engine2.fde_trial_001 import FROZEN_BINDING


REPO = Path(__file__).resolve().parents[1]
FIXTURE = REPO.parent / "full-spectrum-protocol" / "fixtures" / "fde-trial-001" / "0.1.0-rc"
DOCUMENT_KEYS = {
    "actor-and-authority.json": "actor_and_authority",
    "expected-decision.json": "expected_decision",
    "order-facts.json": "order_facts",
    "policy-before.json": "policy_before",
    "policy-proposed.json": "policy_proposed",
    "snapshot-binding.json": "snapshot_binding",
}


def load_protocol_object():
    return {
        key: json.loads((FIXTURE / filename).read_text(encoding="utf-8"))
        for filename, key in DOCUMENT_KEYS.items()
    }


def make_request(protocol_object=None, *, request_id="fde-req-001", key="fde-idem-001", binding=FROZEN_BINDING):
    value = protocol_object or load_protocol_object()
    return EngineRetrievalRequest(
        request_id=request_id,
        idempotency_key=key,
        generation="GEN2",
        protocol_object=value,
        protocol_object_digest=sha256_digest(value),
        snapshot_binding=binding,
    )


class FDETrial001OfflineAdapterTests(unittest.TestCase):
    def setUp(self):
        self.engine = FDETrial001OfflineAdapter()

    def test_frozen_request_returns_fixed_advisory_result(self):
        result = self.engine.retrieve(make_request())
        self.assertIsInstance(result, FDETrial001Result)
        self.assertEqual(
            (result.decision, result.verification_status, result.hard_gate, result.real_action_allowed),
            ("REVIEW_REQUIRED", "FIXTURE_EXPECTATION_ONLY", "FAIL", False),
        )
        self.assertEqual(result.result_digest, result.original_engine_result_digest)
        self.assertNotIn("ALLOW", {item.value for item in FDEDecision})

    def test_result_is_immutable_and_has_no_action_surface(self):
        result = self.engine.retrieve(make_request())
        with self.assertRaises(FrozenInstanceError):
            result.decision = "ALLOW"
        for forbidden in ("approve_refund", "activate_policy", "action_sink", "execute_action"):
            self.assertFalse(hasattr(self.engine, forbidden))

    def test_snapshot_binding_must_match_frozen_contract(self):
        changed = SnapshotBinding(
            engine_commit="f" * 40,
            observer_commit=FROZEN_BINDING.observer_commit,
            kg_commit=FROZEN_BINDING.kg_commit,
            protocol_schema_version=FROZEN_BINDING.protocol_schema_version,
            knowledge_snapshot_ref=FROZEN_BINDING.knowledge_snapshot_ref,
        )
        response = self.engine.retrieve(make_request(binding=changed))
        self.assertEqual(response.error_code, "PROTOCOL_OBJECT_INVALID")

    def test_projected_snapshot_binding_must_equal_request_binding(self):
        value = load_protocol_object()
        value["snapshot_binding"]["payload"]["knowledge_snapshot_ref"] = "synthetic://changed"
        response = self.engine.retrieve(make_request(value))
        self.assertEqual(response.error_code, "PROTOCOL_OBJECT_INVALID")

    def test_all_six_complete_frozen_documents_are_required(self):
        missing = load_protocol_object()
        missing.pop("order_facts")
        unexpected = load_protocol_object()
        unexpected["human_decision"] = {"decision": "APPROVE"}
        self.assertEqual(self.engine.retrieve(make_request(missing)).error_code, "PROTOCOL_OBJECT_INVALID")
        self.assertEqual(self.engine.retrieve(make_request(unexpected)).error_code, "PROTOCOL_OBJECT_INVALID")

    def test_changed_frozen_field_fails_closed_even_with_recomputed_digest(self):
        changed = load_protocol_object()
        changed["expected_decision"]["payload"]["decision"] = "ALLOW"
        response = self.engine.retrieve(make_request(changed))
        self.assertIsInstance(response, ErrorResponse)
        self.assertEqual(response.error_code, "PROTOCOL_OBJECT_INVALID")

    def test_protocol_object_digest_mismatch_fails_closed(self):
        request = make_request()
        request = EngineRetrievalRequest(
            request.request_id,
            request.idempotency_key,
            request.generation,
            request.protocol_object,
            "0" * 64,
            request.snapshot_binding,
        )
        self.assertEqual(self.engine.retrieve(request).error_code, "PROTOCOL_OBJECT_INVALID")

    def test_computation_idempotency_reuses_result(self):
        first = self.engine.retrieve(make_request())
        repeated = self.engine.retrieve(make_request(request_id="fde-req-retry"))
        self.assertIs(first, repeated)

    def test_same_key_different_semantic_request_is_rejected(self):
        first = self.engine.retrieve(make_request())
        self.assertIsInstance(first, FDETrial001Result)
        changed = copy.deepcopy(load_protocol_object())
        changed["order_facts"]["payload"]["order_ref"] = "synthetic-order-002"
        response = self.engine.retrieve(make_request(changed, request_id="fde-req-conflict"))
        self.assertEqual(response.error_code, "IDEMPOTENCY_CONFLICT")


if __name__ == "__main__":
    unittest.main()
