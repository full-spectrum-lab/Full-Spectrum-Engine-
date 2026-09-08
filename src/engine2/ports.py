"""Explicit local ports at the Observer and Knowledge Governance boundaries."""

from typing import Protocol

from .messages import AuditEvent, EngineRetrievalResult


class ObserverProjectionPort(Protocol):
    def project(self, result: EngineRetrievalResult) -> str:
        """Return the projected result digest without changing Engine semantics."""


class KnowledgeGovernanceAuditPort(Protocol):
    def append(self, event: AuditEvent) -> None:
        """Persist a content-level audit event or raise to force fail-closed."""
