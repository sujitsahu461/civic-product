"""Endpoints the other services call. Internal token only."""

from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.departments.models import DepartmentAuthority
from apps.departments.routing import categories_for_user, officers_for_category
from civic_common.auth import IsInternalService


class _InternalView(APIView):
    authentication_classes = []
    permission_classes = [IsInternalService]
    throttle_classes = []


@extend_schema(exclude=True)
class UserCategoriesView(_InternalView):
    """Complaint categories an officer covers through their departments."""

    def get(self, request, user_id):
        return Response({
            "categories": sorted(categories_for_user(user_id)),
            "has_departments": DepartmentAuthority.objects.filter(user_id=user_id).exists(),
        })


@extend_schema(exclude=True)
class CategoryOfficersView(_InternalView):
    """Active officers whose departments cover a category."""

    def get(self, request, category):
        return Response({"user_ids": officers_for_category(category)})


class _IdsSerializer(serializers.Serializer):
    ids = serializers.ListField(child=serializers.UUIDField(), max_length=500)


@extend_schema(exclude=True)
class UserAssignmentsView(_InternalView):
    """POST {"ids": [...]} -> {user id: [department assignments]} for user profiles."""

    def post(self, request):
        serializer = _IdsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = {}
        rows = (
            DepartmentAuthority.objects.filter(user_id__in=serializer.validated_data["ids"])
            .select_related("department")
            .order_by("assigned_at", "id")
        )
        for row in rows:
            result.setdefault(str(row.user_id), []).append({
                "department_public_id": str(row.department.public_id),
                "department_name": row.department.name,
                "designation": row.designation,
                "is_head": row.is_head,
                "assigned_at": row.assigned_at.isoformat(),
            })
        return Response(result)
