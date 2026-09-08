import os
import tempfile
import unittest
from pathlib import Path

from src.engine2 import EngineRetrievalRequest, OfflineEngine, ReplayRequest, SnapshotBinding, SQLiteEvidenceStore
from src.engine2.canonical import sha256_digest
from src.engine2.fixture_runner import run_fixture


REPO = Path(__file__).resolve().parents[1]
PROTOCOL_FIXTURE = REPO.parent / "full-spectrum-protocol" / "fixtures" / "engine2" / "engine2-cross-repo-fixture-0.3.0-rc.yaml"


def handler(_request):
    return "ALLOW", "FIXTURE_EXPECTATION_ONLY", "PASS"


def request():
    obj = {"descriptor": "offline-fixture"}
    binding = SnapshotBinding("e" * 40, "o" * 40, "k" * 40, "schema@commit", "snapshot")
    return EngineRetrievalRequest("req-persist", "idem-persist", "GEN2", obj, sha256_digest(obj), binding)


def semantic_digest(value):
    return sha256_digest({"generation": value.generation, "protocol_object": dict(value.protocol_object), "protocol_object_digest": value.protocol_object_digest, "snapshot_binding": value.snapshot_binding.to_dict()})


class SQLiteEvidenceStoreTests(unittest.TestCase):
    def test_audit_and_replay_survive_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "engine2.sqlite")
            first = SQLiteEvidenceStore(path)
            result = OfflineEngine(handler, audit_store=first, replay_store=first, evidence_manifest_sha256="M" * 64).retrieve(request())
            first.close()

            reopened = SQLiteEvidenceStore(path)
            replay = OfflineEngine(handler, audit_store=reopened, replay_store=reopened).replay(
                ReplayRequest("replay-persist", "audit-req-persist", "M" * 64, semantic_digest(request()), result.result_digest)
            )
            self.assertEqual((replay.outcome, replay.bindings_verified), ("PASS", True))
            self.assertIsNotNone(reopened.get_event("audit-req-persist"))
            reopened.close()

    def test_duplicate_audit_is_append_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SQLiteEvidenceStore(os.path.join(tmp, "engine2.sqlite"))
            engine = OfflineEngine(handler, audit_store=store, replay_store=store)
            self.assertEqual(engine.retrieve(request()).decision, "ALLOW")
            second_engine = OfflineEngine(handler, audit_store=store, replay_store=store)
            error = second_engine.retrieve(request())
            self.assertEqual(error.error_code, "AUDIT_PERSISTENCE_FAILED")
            store.close()

    def test_replay_insert_failure_rolls_back_audit_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = SQLiteEvidenceStore(os.path.join(tmp, "engine2.sqlite"))
            store._conn.execute(
                """CREATE TRIGGER reject_engine2_replay BEFORE INSERT ON engine2_replay_records
                   BEGIN SELECT RAISE(ABORT, 'injected replay failure'); END"""
            )
            response = OfflineEngine(handler, audit_store=store, replay_store=store).retrieve(request())
            self.assertEqual(response.error_code, "AUDIT_PERSISTENCE_FAILED")
            self.assertIsNone(store.get_event("audit-req-persist"))
            store.close()


class FrozenFixtureRunnerTests(unittest.TestCase):
    def test_protocol_fixture_runs_all_cases_locally(self):
        result = run_fixture(PROTOCOL_FIXTURE)
        self.assertEqual(result["total"], 11)
        self.assertEqual(result["passed"], 11)
        self.assertEqual(result["cross_repo_e2e"], "NOT_CONFIRMED")
        self.assertEqual(result["fixture_spec_sha256"], "72D1B9335AECF2E98BDDC0A1929088E75D1CB008C937D8F9498AF58074C2A1DB")


if __name__ == "__main__":
    unittest.main()
