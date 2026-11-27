import logging
from typing import Any, Dict

from django.db.models import Count, Q
from django.utils import timezone

from apps.audit_logs.models import AuditAction, AuditLog

logger = logging.getLogger(__name__)


class AuditLogService:
    """Store and query the audit trail. Other services send entries through their outbox."""

    @classmethod
    def record(cls, event: Dict[str, Any]) -> AuditLog:
        """Store one delivered event. Delivering the same event twice stores it once."""
        entry, created = AuditLog.objects.get_or_create(
            event_id=event["event_id"],
            defaults={
                "actor_id": event.get("actor_id"),
                "actor_email": event.get("actor_email") or "system@civicsetu.internal",
                "actor_role": event.get("actor_role") or "SYSTEM",
                "action": event["action"],
                "entity_type": event["entity_type"],
                "entity_id": event.get("entity_id", ""),
                "ip_address": event.get("ip_address"),
                "user_agent": event.get("user_agent", ""),
                "metadata": event.get("metadata") or {},
                "created_at": event.get("occurred_at") or timezone.now(),
            },
        )
        if created:
            logger.info(
                "AuditLog: %s (%s) -> %s on %s:%s",
                entry.actor_email, entry.actor_role, entry.action, entry.entity_type, entry.entity_id,
            )
        return entry

    @classmethod
    def query_logs(cls, filters: Dict[str, Any]):
        """Filter audit logs based on parameters."""
        queryset = AuditLog.objects.all()

        if filters.get("actor_email"):
            queryset = queryset.filter(actor_email__icontains=filters["actor_email"])

        if filters.get("action"):
            queryset = queryset.filter(action=filters["action"])

        if filters.get("entity_type"):
            queryset = queryset.filter(entity_type__iexact=filters["entity_type"])

        if filters.get("start_date"):
            queryset = queryset.filter(created_at__gte=filters["start_date"])

        if filters.get("end_date"):
            queryset = queryset.filter(created_at__lte=filters["end_date"])

        if filters.get("search"):
            term = filters["search"]
            queryset = queryset.filter(
                Q(actor_email__icontains=term)
                | Q(entity_id__icontains=term)
                | Q(entity_type__icontains=term)
                | Q(action__icontains=term)
            )

        return queryset

    @classmethod
    def get_audit_summary(cls) -> Dict[str, Any]:
        """Aggregate security audit summary for the super admin dashboard."""
        total_logs = AuditLog.objects.count()
        top_actions = list(
            AuditLog.objects.values("action").annotate(count=Count("id")).order_by("-count")[:6]
        )
        actions_by_role = list(
            AuditLog.objects.values("actor_role").annotate(count=Count("id")).order_by("-count")
        )
        security_event_count = AuditLog.objects.filter(
            action__in=[AuditAction.AUTH_LOGIN, AuditAction.AUTH_REGISTER, AuditAction.PASSWORD_CHANGE]
        ).count()

        return {
            "total_audit_events": total_logs,
            "security_events_count": security_event_count,
            "top_actions": top_actions,
            "actions_by_role": actions_by_role,
            "last_active": timezone.now().isoformat(),
        }
