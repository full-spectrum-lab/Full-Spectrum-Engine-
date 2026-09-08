"""Local boundary adapters for exercising the frozen Engine 2 ports.

These adapters deliberately do not import Observer or Knowledge Governance.
They make the Engine-owned side of each boundary executable without claiming
cross-repository compatibility.
"""

from typing import Final

from .messages import AuditEvent, EngineRetrievalResult
from .ports import KnowledgeGovernanceAuditPort


LOCAL_BOUNDARY_SCOPE: Final[str] = "ENGINE2_LOCAL_OFFLINE_BOUNDARY"


class LocalObserverProjectionAdapter:
    """Project an Engine result without changing its semantic digest."""

    scope = LOCAL_BOUNDARY_SCOPE

    def project(self, result: EngineRetrievalResult) -> str:
        if result.result_digest != result.original_engine_result_digest:
            raise ValueError("Engine result is internally inconsistent")
        return result.original_engine_result_digest


class LocalKnowledgeGovernanceAuditAdapter:
    """Delegate audit persistence to an injected local Engine audit port."""

    scope = LOCAL_BOUNDARY_SCOPE

    def __init__(self, audit_port: KnowledgeGovernanceAuditPort):
        self._audit_port = audit_port

    def append(self, event: AuditEvent) -> None:
        self._audit_port.append(event)
