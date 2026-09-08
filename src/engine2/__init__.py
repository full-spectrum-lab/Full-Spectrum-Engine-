"""Engine 2 offline SPI defined by the frozen contract."""

from .adapters import LocalKnowledgeGovernanceAuditAdapter, LocalObserverProjectionAdapter
from .engine import OfflineEngine, ProtocolError
from .messages import (
    AuditEvent,
    EngineRetrievalRequest,
    EngineRetrievalResult,
    ErrorResponse,
    ReplayRequest,
    ReplayResult,
    SnapshotBinding,
)
from .stores import InMemoryAuditStore, InMemoryReplayStore, SQLiteEvidenceStore

__all__ = [
    "AuditEvent",
    "EngineRetrievalRequest",
    "EngineRetrievalResult",
    "ErrorResponse",
    "InMemoryAuditStore",
    "InMemoryReplayStore",
    "LocalKnowledgeGovernanceAuditAdapter",
    "LocalObserverProjectionAdapter",
    "OfflineEngine",
    "ProtocolError",
    "ReplayRequest",
    "ReplayResult",
    "SQLiteEvidenceStore",
    "SnapshotBinding",
]
