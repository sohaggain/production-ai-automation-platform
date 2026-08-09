"""
Role-Based Access Control.

Roles are intentionally simple and additive. Extend `ROLE_PERMISSIONS` rather than
scattering role checks across route handlers.
"""
from enum import Enum


class Role(str, Enum):
    ADMIN = "admin"
    OPERATOR = "operator"   # can run agents, approve actions
    VIEWER = "viewer"       # read-only


class Permission(str, Enum):
    AGENT_RUN = "agent:run"
    AGENT_APPROVE = "agent:approve"
    RAG_INGEST = "rag:ingest"
    RAG_QUERY = "rag:query"
    INTEGRATION_MANAGE = "integration:manage"
    USER_MANAGE = "user:manage"
    READ_ONLY = "read:only"


ROLE_PERMISSIONS: dict[Role, set[Permission]] = {
    Role.ADMIN: {
        Permission.AGENT_RUN,
        Permission.AGENT_APPROVE,
        Permission.RAG_INGEST,
        Permission.RAG_QUERY,
        Permission.INTEGRATION_MANAGE,
        Permission.USER_MANAGE,
        Permission.READ_ONLY,
    },
    Role.OPERATOR: {
        Permission.AGENT_RUN,
        Permission.AGENT_APPROVE,
        Permission.RAG_QUERY,
        Permission.READ_ONLY,
    },
    Role.VIEWER: {
        Permission.READ_ONLY,
    },
}


def has_permission(role: Role, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())


class PermissionDenied(Exception):
    pass


def require_permission(role: Role, permission: Permission) -> None:
    if not has_permission(role, permission):
        raise PermissionDenied(f"Role '{role}' lacks permission '{permission}'")
