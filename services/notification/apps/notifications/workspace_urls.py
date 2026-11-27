from django.urls import path

from apps.notifications.views import (
    WorkspaceMarkAllReadView,
    WorkspaceMarkReadView,
    WorkspaceNotificationListView,
    WorkspaceUnreadCountView,
)

urlpatterns = [
    path("", WorkspaceNotificationListView.as_view(), name="authority-notification-list"),
    path("unread-count/", WorkspaceUnreadCountView.as_view(), name="authority-notification-unread-count"),
    path("mark-read/", WorkspaceMarkReadView.as_view(), name="authority-notification-mark-read"),
    path("mark-all-read/", WorkspaceMarkAllReadView.as_view(), name="authority-notification-mark-all-read"),
]
