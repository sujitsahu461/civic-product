"""Who may see or act on which complaints.

One place for the role rules, so the complaint list, the officer queue,
dashboards, analytics and detail views all agree:

- SUPER_ADMIN: every complaint.
- AUTHORITY: complaints whose category belongs to one of the officer's
  departments, plus any complaint assigned to them directly. An officer with
  no department sees only direct assignments.
- CITIZEN: their own complaints.
- Anyone else: nothing.

Which categories an officer covers is decided by the Department service, which
owns departments and the routing rules. This module asks it (the answer is
cached briefly) and applies the result to complaint queries.
"""

from django.db.models import Q

from apps.complaints.models import Complaint
from apps.userrefs.models import UserRef
from civic_common.clients import DepartmentClient
from civic_common.enums import UserRole


def categories_for_user(user):
    """Categories covered by all departments an officer is assigned to."""
    if not user or not getattr(user, "is_authenticated", False):
        return set()
    return DepartmentClient.categories_for_user(user.public_id)


def has_departments(user):
    """True if the officer belongs to at least one department."""
    return DepartmentClient.has_departments(user.public_id)


def officer_scope_q(user):
    """Q filter for the complaints an officer may see."""
    return Q(category__in=categories_for_user(user)) | Q(assigned_authority=user)


def scope_complaints(queryset, user):
    """Restrict a Complaint queryset to what ``user`` may see."""
    if not user or not getattr(user, "is_authenticated", False):
        return queryset.none()
    role = getattr(user, "role", None)
    if role == UserRole.SUPER_ADMIN:
        return queryset
    if role == UserRole.AUTHORITY:
        return queryset.filter(officer_scope_q(user))
    if role == UserRole.CITIZEN:
        return queryset.filter(citizen=user)
    return queryset.none()


def can_access_complaint(user, complaint):
    """True if ``user`` may view (and, for staff, act on) this complaint."""
    if not user or not getattr(user, "is_authenticated", False) or complaint is None:
        return False
    role = getattr(user, "role", None)
    if role == UserRole.SUPER_ADMIN:
        return True
    if role == UserRole.CITIZEN:
        return complaint.citizen_id == user.id
    if role == UserRole.AUTHORITY:
        if complaint.assigned_authority_id == user.id:
            return True
        return complaint.category in categories_for_user(user)
    return False


def officers_for_category(category):
    """Active officers whose departments cover ``category`` (local user rows, refreshed from Identity)."""
    officer_ids = DepartmentClient.officers_for_category(category)
    if not officer_ids:
        return []
    return [u for u in UserRef.objects.resolve_many(officer_ids) if u.is_active and u.role == UserRole.AUTHORITY]


def scoped_complaint_or_none(user, public_id):
    """Fetch a complaint by UUID only if ``user`` may see it (else None)."""
    queryset = Complaint.objects.select_related("citizen", "assigned_authority")
    return scope_complaints(queryset, user).filter(public_id=public_id).first()
