# Feature and dependency inventory

Baseline 6c81637. Presence does not establish reachability. See route checklist and test results for coverage.

- [ ] backend/apps/accounts/models.py UserRole, UserStatus, UserManager, User

- [ ] backend/apps/accounts/permissions.py IsCitizen, IsAuthority, IsSuperAdmin, IsAuthorityOrSuperAdmin

- [ ] backend/apps/accounts/views.py CaptchaView, RegisterView, LoginView, RefreshTokenView, LogoutView, MeView, ForgotPasswordView, ResetPasswordView, VerifyTokenView

- [ ] backend/apps/audit_logs/models.py AuditAction, AuditLog

- [ ] backend/apps/audit_logs/permissions.py

- [ ] backend/apps/audit_logs/views.py AuditLogPagination, AuditLogListView, AuditLogDetailView, AuditLogSummaryView

- [ ] backend/apps/authority/views.py AuthorityDashboardSummaryView, AuthorityDashboardRecentView, AuthorityComplaintListView, AuthorityComplaintDetailView, AuthorityStatusUpdateView, AuthorityResolutionNotesView, AuthorityResolutionImageView, AuthorityPriorityUpdateView, AuthorityComplaintStatsView, AuthorityDepartmentPerformanceView, AuthorityPriorityBreakdownView, NotificationListView, NotificationUnreadCountView, NotificationMarkReadView, NotificationMarkAllReadView

- [ ] backend/apps/complaint_history/models.py HistoryAction, ComplaintHistory

- [ ] backend/apps/complaint_images/models.py AttachmentType, ComplaintImage, ComplaintAttachment

- [ ] backend/apps/complaints/models.py ComplaintStatus, ComplaintPriority, ComplaintCategory, generate_tracking_code, Complaint

- [ ] backend/apps/complaints/permissions.py IsComplaintOwnerOrAuthorityOrAdmin, CanManageComplaintStatus

- [ ] backend/apps/complaints/views.py ComplaintListView, ComplaintCreateView, ComplaintDetailView, ComplaintStatusUpdateView, ComplaintAssignView, ComplaintImageUploadView, ComplaintAttachmentUploadView, ComplaintTimelineView, ComplaintTrackingView

- [ ] backend/apps/core/models.py HostedUpload, OutboxStatus, OutboxEvent, ProcessedEvent

- [ ] backend/apps/departments/models.py DepartmentStatus, Department, DepartmentAuthority

- [ ] backend/apps/departments/permissions.py IsDepartmentMember

- [ ] backend/apps/departments/views.py DepartmentListView, DepartmentCreateView, DepartmentDetailView, DepartmentUpdateView, DepartmentDeactivateView, DepartmentAuthorityListView, AssignAuthorityView, RemoveAuthorityView, UpdateAuthorityView, DepartmentStatisticsView

- [ ] backend/apps/feedback/models.py SatisfactionLevel, ResolutionQuality, TimelinessRating, Feedback

- [ ] backend/apps/feedback/permissions.py

- [ ] backend/apps/feedback/views.py SubmitFeedbackView, ComplaintFeedbackDetailView, CitizenFeedbackListView, DepartmentFeedbackStatsView, AuthorityFeedbackStatsView, AuthorityFeedbackListView

- [ ] backend/apps/notifications/models.py NotificationType, Notification

- [ ] backend/apps/notifications/views.py NotificationListView, NotificationMarkReadView, NotificationMarkAllReadView

- [ ] backend/apps/users/permissions.py IsProfileOwner, IsActiveUser

- [ ] backend/apps/users/views.py CitizenProfileView, AuthorityProfileView, AdminProfileView, UpdateProfileView, UploadProfileImageView, ChangePasswordView, UserSearchView, UserDetailView, AdminUserCreateView

## backend/requirements.in

- Django==6.0.10
- djangorestframework==3.18.3
- djangorestframework-simplejwt==5.5.1
- drf-spectacular==0.30.0
- django-cors-headers==4.9.0
- django-environ==0.14.0
- psycopg2-binary==2.9.12
- Pillow>=10.4.0
- gunicorn==22.0.0
- whitenoise>=6.6.0

## backend/requirements.txt

- asgiref==3.13.0
- attrs==26.1.0
- django==6.0.10
- django-cors-headers==4.9.0
- django-environ==0.14.0
- djangorestframework==3.18.3
- djangorestframework-simplejwt==5.5.1
- drf-spectacular==0.30.0
- gunicorn==22.0.0
- inflection==0.5.1
- jsonschema==4.26.0
- jsonschema-specifications==2025.9.1
- packaging==26.3
- pillow==13.0.0
- psycopg2-binary==2.9.12
- pyjwt==2.15.1
- pyyaml==6.0.3
- referencing==0.37.0
- rpds-py==2026.9.1
- sqlparse==0.6.1
- tzdata==2026.6
- uritemplate==4.2.0
- whitenoise==6.12.0

## frontend/mobile/package.json

- @expo-google-fonts/mukta ^0.4.1
- @expo-google-fonts/rozha-one ^0.4.1
- @expo/metro-runtime ~58.0.17
- @expo/vector-icons ^15.0.2
- @react-native-community/netinfo 12.0.1
- @react-navigation/bottom-tabs ^7.21.0
- @react-navigation/native ^7.5.1
- @react-navigation/native-stack ^7.21.0
- @types/leaflet ^1.9.22
- expo ~58.0.23
- expo-audio ~58.0.11
- expo-clipboard ~58.0.4
- expo-file-system ~58.0.13
- expo-font ~58.0.11
- expo-image-picker ~58.0.10
- expo-location ~58.0.20
- expo-secure-store ~58.0.2
- expo-splash-screen ~58.0.13
- expo-status-bar ~58.0.4
- leaflet ^1.9.4
- react 19.3.0
- react-dom 19.3.0
- react-native 0.88.1
- react-native-maps 1.29.11
- react-native-safe-area-context ~5.11.1
- react-native-screens ~4.30.1
- react-native-web ~0.21.4
- @types/react ~19.3.0
- typescript ~6.0.3
- vitest ^5.1.0

- [ ] frontend/mobile/src/screens/AuthScreen.tsx

- [ ] frontend/mobile/src/screens/ComplaintDetailsScreen.tsx

- [ ] frontend/mobile/src/screens/ComplaintsScreen.tsx

- [ ] frontend/mobile/src/screens/DraftsScreen.tsx

- [ ] frontend/mobile/src/screens/HomeScreen.tsx

- [ ] frontend/mobile/src/screens/LandingScreen.tsx

- [ ] frontend/mobile/src/screens/NotificationsScreen.tsx

- [ ] frontend/mobile/src/screens/ProfileScreen.tsx

- [ ] frontend/mobile/src/screens/ReportScreen.tsx

- [ ] frontend/mobile/src/screens/TrackScreen.tsx

## frontend/web/package.json

- axios ^1.19.0
- i18next ^26.4.3
- leaflet ^1.9.4
- react ^19.2.8
- react-dom ^19.2.8
- react-i18next ^17.0.16
- react-leaflet ^5.0.0
- react-router-dom ^7.18.2
- zustand ^5.0.14
- @types/leaflet ^1.9.22
- @types/react ^19.2.17
- @types/react-dom ^19.2.3
- @vitejs/plugin-react ^6.0.4
- oxlint ^1.75.0
- typescript ^7.0.2
- vite ^8.2.0

- [ ] frontend/web/src/pages/AuthorityLogin.tsx

- [ ] frontend/web/src/pages/CitizenLogin.tsx

- [ ] frontend/web/src/pages/CitizenSignup.tsx

- [ ] frontend/web/src/pages/Landing.jsx

- [ ] frontend/web/src/pages/Login.tsx

- [ ] frontend/web/src/pages/MapView.tsx

- [ ] frontend/web/src/pages/ResetPassword.tsx

- [ ] frontend/web/src/pages/Signup.tsx

- [ ] frontend/web/src/pages/StaffAccess.tsx

- [ ] frontend/web/src/pages/StaffAccountNotice.tsx

- [ ] frontend/web/src/pages/SuperAdminLogin.tsx

- [ ] frontend/web/src/pages/authority/AuthorityAnalytics.tsx

- [ ] frontend/web/src/pages/authority/AuthorityDashboard.tsx

- [ ] frontend/web/src/pages/authority/AuthorityNotifications.tsx

- [ ] frontend/web/src/pages/authority/AuthorityProfile.tsx

- [ ] frontend/web/src/pages/authority/ComplaintManagement.tsx

- [ ] frontend/web/src/pages/citizen/CitizenDashboard.tsx

- [ ] frontend/web/src/pages/citizen/CitizenNotifications.tsx

- [ ] frontend/web/src/pages/citizen/CitizenProfile.tsx

- [ ] frontend/web/src/pages/citizen/ComplaintHistory.tsx

- [ ] frontend/web/src/pages/citizen/SubmitComplaint.tsx

- [ ] frontend/web/src/pages/citizen/TrackComplaint.tsx

- [ ] frontend/web/src/pages/superadmin/AuthorityManagement.tsx

- [ ] frontend/web/src/pages/superadmin/DepartmentManagement.tsx

- [ ] frontend/web/src/pages/superadmin/SuperAdminDashboard.tsx

- [ ] frontend/web/src/pages/superadmin/SystemAnalytics.tsx

- [ ] frontend/web/src/pages/superadmin/SystemComplaintManagement.tsx

- [ ] frontend/web/src/pages/superadmin/UserManagement.tsx

## package.json

- concurrently ^9.2.1
- nodemon ^3.1.10


- [ ] services/audit/apps/audit_logs/management/commands/import_monolith.py Command

- [ ] services/audit/apps/audit_logs/models.py AuditLog

- [ ] services/audit/apps/audit_logs/views.py AuditLogPagination, AuditLogListView, AuditLogDetailView, AuditLogSummaryView

## services/audit/requirements.txt



- [ ] services/common/civic_common/outbox/management/commands/relay_outbox.py Command

- [ ] services/common/civic_common/outbox/models.py OutboxEvent


- [ ] services/department/apps/departments/management/commands/import_monolith.py Command

- [ ] services/department/apps/departments/management/commands/seed_demo.py Command

- [ ] services/department/apps/departments/models.py DepartmentStatus, Department, DepartmentAuthority

- [ ] services/department/apps/departments/permissions.py IsDepartmentMember

- [ ] services/department/apps/departments/views.py DepartmentListView, DepartmentCreateView, DepartmentDetailView, DepartmentUpdateView, DepartmentDeactivateView, DepartmentAuthorityListView, AssignAuthorityView, RemoveAuthorityView, UpdateAuthorityView, DepartmentStatisticsView

## services/department/requirements.txt


- [ ] services/grievance/apps/authority/views.py AuthorityDashboardSummaryView, AuthorityDashboardRecentView, AuthorityComplaintListView, AuthorityComplaintDetailView, AuthorityStatusUpdateView, AuthorityResolutionNotesView, AuthorityResolutionImageView, AuthorityPriorityUpdateView, AuthorityComplaintStatsView, AuthorityDepartmentPerformanceView, AuthorityPriorityBreakdownView

- [ ] services/grievance/apps/complaint_history/models.py HistoryAction, ComplaintHistory

- [ ] services/grievance/apps/complaint_images/models.py AttachmentType, ComplaintImage, ComplaintAttachment


- [ ] services/grievance/apps/complaints/management/commands/import_monolith.py Command

- [ ] services/grievance/apps/complaints/management/commands/seed_demo.py Command

- [ ] services/grievance/apps/complaints/models.py ComplaintStatus, ComplaintPriority, generate_tracking_code, Complaint

- [ ] services/grievance/apps/complaints/permissions.py IsComplaintOwnerOrAuthorityOrAdmin, CanManageComplaintStatus

- [ ] services/grievance/apps/complaints/views.py ComplaintListView, ComplaintCreateView, ComplaintDetailView, ComplaintStatusUpdateView, ComplaintAssignView, ComplaintImageUploadView, ComplaintAttachmentUploadView, ComplaintTimelineView, ComplaintTrackingView

- [ ] services/grievance/apps/feedback/models.py SatisfactionLevel, ResolutionQuality, TimelinessRating, Feedback

- [ ] services/grievance/apps/feedback/permissions.py

- [ ] services/grievance/apps/feedback/views.py SubmitFeedbackView, ComplaintFeedbackDetailView, CitizenFeedbackListView, DepartmentFeedbackStatsView, AuthorityFeedbackStatsView, AuthorityFeedbackListView

- [ ] services/grievance/apps/userrefs/models.py UserRefManager, UserRef

## services/grievance/requirements.txt

- Pillow>=10.4.0


- [ ] services/identity/apps/accounts/management/commands/import_monolith.py Command

- [ ] services/identity/apps/accounts/management/commands/issue_token.py Command

- [ ] services/identity/apps/accounts/management/commands/seed_demo.py Command

- [ ] services/identity/apps/accounts/models.py UserManager, User

- [ ] services/identity/apps/accounts/permissions.py

- [ ] services/identity/apps/accounts/views.py CaptchaView, RegisterView, LoginView, RefreshTokenView, LogoutView, MeView, ForgotPasswordView, ResetPasswordView, VerifyTokenView

- [ ] services/identity/apps/users/permissions.py IsProfileOwner

- [ ] services/identity/apps/users/views.py CitizenProfileView, AuthorityProfileView, AdminProfileView, UpdateProfileView, UploadProfileImageView, ChangePasswordView, UserSearchView, UserDetailView, AdminUserCreateView

## services/identity/requirements.txt

- Pillow>=10.4.0


- [ ] services/notification/apps/notifications/management/commands/import_monolith.py Command

- [ ] services/notification/apps/notifications/models.py Notification

- [ ] services/notification/apps/notifications/views.py NotificationListView, NotificationMarkReadView, NotificationMarkAllReadView, WorkspaceNotificationListView, WorkspaceUnreadCountView, WorkspaceMarkReadView, WorkspaceMarkAllReadView

## services/notification/requirements.txt


## tools/reports/requirements.txt

- reportlab==5.1.0

## Shared service packages

Candidate dependencies from services/common/pyproject.toml. Both application architectures now pin Django 6.0.11. Earlier entries record the baseline.

- Django==6.0.11
- djangorestframework==3.18.3
- djangorestframework-simplejwt[crypto]==5.5.1
- drf-spectacular==0.30.0
- django-cors-headers==4.9.0
- django-environ==0.14.0
- psycopg2-binary==2.9.12
- gunicorn==22.0.0
- whitenoise>=6.6.0
- requests>=2.32
