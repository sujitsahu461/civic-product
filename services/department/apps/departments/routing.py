"""Which complaint categories a department handles, and which officers cover a category.

This is the routing rule the Grievance service asks about. A department's
categories are derived from words in its name.
"""

from apps.departments.models import DepartmentAuthority
from apps.departments.users import get_users
from civic_common.routing import DEPARTMENT_CATEGORY_RULES, categories_for_department_name

__all__ = [
    "DEPARTMENT_CATEGORY_RULES",
    "categories_for_department_name",
    "categories_for_user",
    "officers_for_category",
]


def categories_for_user(user_id):
    """Categories covered by all departments an officer is assigned to."""
    names = DepartmentAuthority.objects.filter(user_id=user_id).values_list("department__name", flat=True)
    categories = set()
    for name in names:
        categories |= categories_for_department_name(name)
    return categories


def officers_for_category(category):
    """UUID strings of the active officers whose departments cover ``category``."""
    candidate_ids = set()
    for row in DepartmentAuthority.objects.select_related("department"):
        if category in categories_for_department_name(row.department.name):
            candidate_ids.add(str(row.user_id))
    if not candidate_ids:
        return []
    users = get_users(candidate_ids)
    return sorted(uid for uid in candidate_ids if uid in users and users[uid].is_active_officer)
