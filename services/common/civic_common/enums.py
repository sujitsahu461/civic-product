"""Values shared by every service. They are part of the public API, so do not rename them."""

from django.db import models
from django.utils.translation import gettext_lazy as _


class UserRole(models.TextChoices):
    CITIZEN = "CITIZEN", _("Citizen")
    AUTHORITY = "AUTHORITY", _("Authority")
    SUPER_ADMIN = "SUPER_ADMIN", _("Super Admin")


class UserStatus(models.TextChoices):
    ACTIVE = "ACTIVE", _("Active")
    INACTIVE = "INACTIVE", _("Inactive")
    SUSPENDED = "SUSPENDED", _("Suspended")


class ComplaintCategory(models.TextChoices):
    ROAD = "ROAD", _("Road & Infrastructure")
    WATER = "WATER", _("Water Supply")
    ELECTRICITY = "ELECTRICITY", _("Electricity")
    GARBAGE = "GARBAGE", _("Garbage & Waste")
    DRAINAGE = "DRAINAGE", _("Drainage & Sewage")
    SANITATION = "SANITATION", _("Sanitation & Hygiene")
    STREET_LIGHT = "STREET_LIGHT", _("Street Light")
    PARKS = "PARKS", _("Parks & Public Spaces")
    NOISE = "NOISE", _("Noise Pollution")
    OTHER = "OTHER", _("Other")


class AuditAction(models.TextChoices):
    AUTH_LOGIN = "AUTH_LOGIN", _("User Login")
    AUTH_LOGOUT = "AUTH_LOGOUT", _("User Logout")
    AUTH_REGISTER = "AUTH_REGISTER", _("User Registration")
    PASSWORD_CHANGE = "PASSWORD_CHANGE", _("Password Changed")
    PROFILE_UPDATE = "PROFILE_UPDATE", _("Profile Updated")

    COMPLAINT_CREATED = "COMPLAINT_CREATED", _("Complaint Created")
    COMPLAINT_STATUS_UPDATE = "COMPLAINT_STATUS_UPDATE", _("Complaint Status Updated")
    COMPLAINT_PRIORITY_UPDATE = "COMPLAINT_PRIORITY_UPDATE", _("Complaint Priority Updated")
    COMPLAINT_ASSIGNED = "COMPLAINT_ASSIGNED", _("Authority Assigned to Complaint")

    DEPARTMENT_CREATED = "DEPARTMENT_CREATED", _("Department Created")
    DEPARTMENT_UPDATED = "DEPARTMENT_UPDATED", _("Department Updated")
    AUTHORITY_ASSIGNED = "AUTHORITY_ASSIGNED", _("Authority Assigned to Department")

    FEEDBACK_SUBMITTED = "FEEDBACK_SUBMITTED", _("Feedback Submitted")
    SYSTEM_EVENT = "SYSTEM_EVENT", _("System Event")


class NotificationType(models.TextChoices):
    COMPLAINT_ASSIGNED = "COMPLAINT_ASSIGNED", _("Complaint Assigned")
    STATUS_CHANGED = "STATUS_CHANGED", _("Status Changed")
    NEW_COMPLAINT = "NEW_COMPLAINT", _("New Complaint")
    RESOLUTION_UPDATE = "RESOLUTION_UPDATE", _("Resolution Update")
    PRIORITY_CHANGED = "PRIORITY_CHANGED", _("Priority Changed")
    SYSTEM = "SYSTEM", _("System Notification")
