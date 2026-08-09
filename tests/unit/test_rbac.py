import pytest

from src.core.rbac import Permission, Role, has_permission, require_permission, PermissionDenied


def test_admin_has_all_permissions():
    assert has_permission(Role.ADMIN, Permission.USER_MANAGE)
    assert has_permission(Role.ADMIN, Permission.AGENT_RUN)


def test_viewer_cannot_run_agents():
    assert not has_permission(Role.VIEWER, Permission.AGENT_RUN)


def test_require_permission_raises_for_insufficient_role():
    with pytest.raises(PermissionDenied):
        require_permission(Role.VIEWER, Permission.AGENT_RUN)


def test_require_permission_passes_for_sufficient_role():
    require_permission(Role.OPERATOR, Permission.AGENT_RUN)  # should not raise
