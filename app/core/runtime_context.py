from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass


trace_id_var: ContextVar[str | None] = ContextVar('trace_id', default=None)
request_id_var: ContextVar[str | None] = ContextVar('request_id', default=None)
user_id_var: ContextVar[str | None] = ContextVar('user_id', default=None)
actor_var: ContextVar[str | None] = ContextVar('actor', default=None)
role_var: ContextVar[str | None] = ContextVar('role', default=None)


@dataclass(slots=True)
class RuntimeContext:
    trace_id: str | None = None
    request_id: str | None = None
    user_id: str | None = None
    actor: str | None = None
    role: str | None = None


def set_runtime_context(*, trace_id: str | None = None, request_id: str | None = None, user_id: str | None = None, actor: str | None = None, role: str | None = None) -> RuntimeContext:
    if trace_id is not None:
        trace_id_var.set(trace_id)
    if request_id is not None:
        request_id_var.set(request_id)
    if user_id is not None:
        user_id_var.set(user_id)
    if actor is not None:
        actor_var.set(actor)
    if role is not None:
        role_var.set(role)
    return get_runtime_context()


def get_runtime_context() -> RuntimeContext:
    return RuntimeContext(
        trace_id=trace_id_var.get(),
        request_id=request_id_var.get(),
        user_id=user_id_var.get(),
        actor=actor_var.get(),
        role=role_var.get(),
    )
