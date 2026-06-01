from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from app.core.runtime_context import RuntimeContext
from app.repositories.profile_repository import ProfileRepository


class ObservabilityService:
    def __init__(self, repository: ProfileRepository) -> None:
        self.repository = repository

    def record_request(self, *, path: str, method: str, status_code: int, duration_ms: float, runtime: RuntimeContext) -> None:
        payload = {
            'timestamp': datetime.now(UTC).isoformat(),
            'path': path,
            'method': method,
            'status_code': status_code,
            'duration_ms': round(duration_ms, 2),
            'trace_id': runtime.trace_id,
            'request_id': runtime.request_id,
            'user_id': runtime.user_id,
            'actor': runtime.actor,
            'role': runtime.role,
        }
        self.repository.record_request_trace(payload)
        self.repository.add_audit_event(
            category='http_request',
            action=f'{method} {path}',
            actor=runtime.actor,
            status='error' if status_code >= 400 else 'success',
            trace_id=runtime.trace_id,
            metadata=payload,
        )

    def summary(self) -> dict[str, Any]:
        return self.repository.get_observability_summary()
