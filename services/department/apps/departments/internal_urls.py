from django.urls import path

from apps.departments.internal import CategoryOfficersView, UserAssignmentsView, UserCategoriesView

urlpatterns = [
    path("users/assignments/", UserAssignmentsView.as_view(), name="internal-user-assignments"),
    path("users/<uuid:user_id>/categories/", UserCategoriesView.as_view(), name="internal-user-categories"),
    path("categories/<str:category>/officers/", CategoryOfficersView.as_view(), name="internal-category-officers"),
]
