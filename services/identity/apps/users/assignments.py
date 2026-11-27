"""Department assignments shown on user profiles.

They belong to the Department service. A profile is still returned (with no
departments) when that service cannot be reached.
"""

import logging

from rest_framework import serializers

from civic_common.clients import DepartmentClient, ServiceUnavailable
from civic_common.enums import UserRole

logger = logging.getLogger(__name__)


def _fetch(user_ids):
    try:
        return DepartmentClient.assignments_for_users(user_ids)
    except ServiceUnavailable as exc:
        logger.warning("Department assignments unavailable: %s", exc)
        return {}


def assignments_for(serializer, user):
    """Assignments of one user, from the list prefetch when there is one."""
    if user.role == UserRole.CITIZEN:
        return []
    cache = getattr(serializer.root, "_assignment_cache", None)
    if cache is None:
        cache = serializer.root._assignment_cache = {}
    key = str(user.public_id)
    if key not in cache:
        cache[key] = _fetch([key]).get(key, [])
    return cache[key]


class AssignmentPrefetchList(serializers.ListSerializer):
    """Fetch the assignments of every officer on the page in one call."""

    def to_representation(self, data):
        items = list(data.all()) if hasattr(data, "all") else list(data)
        officer_ids = [str(u.public_id) for u in items if u.role != UserRole.CITIZEN]
        if officer_ids:
            found = _fetch(officer_ids)
            self.root._assignment_cache = {uid: found.get(uid, []) for uid in officer_ids}
        return super().to_representation(items)
