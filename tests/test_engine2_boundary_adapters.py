import unittest

from src.engine2 import (
    AuditEvent,
    EngineRetrievalResult,
    InMemoryAuditStore,
    LocalKnowledgeGovernanceAuditAdapter,
    LocalObserverProjectionAdapter,
)


class LocalObserverProjectionAdapterTests(unittest.TestCase):
    def test_projection_preserves_engine_digest(self):
        result = EngineRetrievalResult("req-1", "GEN2", "ALLOW", "VERIFIED", "a" * 64, "PASS", "a" * 64)
        self.assertEqual(LocalObserverProjectionAdapter().project(result), "a" * 64)

    def test_projection_rejects_internally_inconsistent_result(self):
        result = EngineRetrievalResult("req-1", "GEN2", "ALLOW", "VERIFIED", "a" * 64, "PASS", "b" * 64)
        with self.assertRaisesRegex(ValueError, "internally inconsistent"):
            LocalObserverProjectionAdapter().project(result)


class LocalKnowledgeGovernanceAuditAdapterTests(unittest.TestCase):
    def test_append_delegates_to_local_audit_port(self):
        store = InMemoryAuditStore()
        adapter = LocalKnowledgeGovernanceAuditAdapter(store)
        event = AuditEvent("evt-1", "req-1", "ENGINE_RETRIEVAL", "ALLOW", "NONE", "i" * 64, "o" * 64)
        adapter.append(event)
        self.assertEqual(store.get("evt-1"), event)

    def test_append_preserves_fail_closed_error(self):
        adapter = LocalKnowledgeGovernanceAuditAdapter(InMemoryAuditStore(fail_writes=True))
        event = AuditEvent("evt-1", "req-1", "ENGINE_RETRIEVAL", "ALLOW", "NONE", "i" * 64, "o" * 64)
        with self.assertRaises(OSError):
            adapter.append(event)


if __name__ == "__main__":
    unittest.main()
