from datetime import UTC, datetime

from app.schemas import AuditEvent


def audit_event(actor: str, action: str, entity: str, payload: dict) -> AuditEvent:
    return AuditEvent(at=datetime.now(UTC), actor=actor, action=action, entity=entity, payload=payload)
