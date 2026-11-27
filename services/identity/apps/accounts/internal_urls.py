from django.urls import path

from apps.accounts.internal import GuestUserView, UserListView, UserLookupView

urlpatterns = [
    path("", UserListView.as_view(), name="internal-user-list"),
    path("lookup/", UserLookupView.as_view(), name="internal-user-lookup"),
    path("guest/", GuestUserView.as_view(), name="internal-user-guest"),
]
