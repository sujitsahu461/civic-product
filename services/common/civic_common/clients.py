"""HTTP clients for calls between services.

Each call sends the shared internal token, uses a short timeout, and caches
read results briefly. Tests replace these calls with ``civic_common.testing``.
"""

import logging

import requests
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)


class ServiceUnavailable(Exception):
    """Another service could not be reached or answered with an error."""


def call(base_url, method, path, *, params=None, json=None, timeout=None):
    url = f"{base_url.rstrip('/')}{path}"
    try:
        response = requests.request(
            method,
            url,
            params=params,
            json=json,
            headers={"X-Internal-Token": settings.INTERNAL_SERVICE_TOKEN},
            timeout=timeout or settings.INTERNAL_HTTP_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise ServiceUnavailable(f"{method} {url} failed: {exc}") from exc
    if response.status_code == 404:
        return None
    if response.status_code >= 400:
        raise ServiceUnavailable(f"{method} {url} returned {response.status_code}")
    return response.json() if response.content else None


def _cached(key, loader):
    ttl = settings.INTERNAL_CACHE_SECONDS
    if ttl <= 0:
        return loader()
    hit = cache.get(key)
    if hit is not None:
        return hit
    value = loader()
    if value is not None:
        cache.set(key, value, ttl)
    return value


class IdentityClient:
    """User data owned by the Identity service."""

    @staticmethod
    def lookup_users(public_ids):
        """Return {uuid string: user dict} for the given ids. Unknown ids are left out."""
        ids = sorted({str(i) for i in public_ids if i})
        if not ids:
            return {}
        found, missing = {}, []
        ttl = settings.INTERNAL_CACHE_SECONDS
        for uid in ids:
            hit = cache.get(f"identity:user:{uid}") if ttl > 0 else None
            if hit is not None:
                found[uid] = hit
            else:
                missing.append(uid)
        if missing:
            rows = call(settings.IDENTITY_URL, "POST", "/internal/users/lookup/", json={"ids": missing}) or []
            for row in rows:
                found[str(row["public_id"])] = row
                if ttl > 0:
                    cache.set(f"identity:user:{row['public_id']}", row, ttl)
        return found

    @classmethod
    def get_user(cls, public_id):
        return cls.lookup_users([public_id]).get(str(public_id))

    @classmethod
    def safe_lookup(cls, public_ids):
        """Like lookup_users, but returns {} when Identity is unreachable (display data only)."""
        try:
            return cls.lookup_users(public_ids)
        except ServiceUnavailable as exc:
            logger.warning("Identity lookup failed: %s", exc)
            return {}

    @staticmethod
    def list_users(roles, active_only=True):
        """Users with one of ``roles`` (list of user dicts)."""
        params = {"roles": ",".join(str(r) for r in roles), "active": "1" if active_only else "0"}
        return call(settings.IDENTITY_URL, "GET", "/internal/users/", params=params) or []

    @staticmethod
    def guest_user():
        """The locked shared account that owns complaints filed without signing in."""
        return _cached("identity:guest", lambda: call(settings.IDENTITY_URL, "GET", "/internal/users/guest/"))


class DepartmentClient:
    """Departments, officer assignments and routing rules owned by the Department service."""

    @staticmethod
    def officer_scope(user_id):
        """{"categories": [...], "has_departments": bool} for one officer."""
        data = _cached(
            f"department:scope:{user_id}",
            lambda: call(settings.DEPARTMENT_URL, "GET", f"/internal/users/{user_id}/categories/"),
        )
        return data or {"categories": [], "has_departments": False}

    @classmethod
    def categories_for_user(cls, user_id):
        """Complaint categories covered by the departments an officer belongs to."""
        return set(cls.officer_scope(user_id).get("categories", []))

    @classmethod
    def has_departments(cls, user_id):
        """True if the officer is assigned to at least one department."""
        return bool(cls.officer_scope(user_id).get("has_departments"))

    @staticmethod
    def officers_for_category(category):
        """UUID strings of the officers whose departments cover ``category``."""
        data = call(settings.DEPARTMENT_URL, "GET", f"/internal/categories/{category}/officers/")
        return list((data or {}).get("user_ids", []))

    @staticmethod
    def assignments_for_users(user_ids):
        """Department assignments of several officers: {uuid string: [assignment dicts]}."""
        ids = sorted({str(i) for i in user_ids if i})
        if not ids:
            return {}
        return call(settings.DEPARTMENT_URL, "POST", "/internal/users/assignments/", json={"ids": ids}) or {}

