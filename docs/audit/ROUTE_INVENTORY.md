# Route checklist

Baseline 6c81637. Each unchecked route needs individual browser or contract sign-off, including access, invalid inputs, network errors, persistence, keyboard and deep links. Suite results are separate.

## backend/apps/accounts/urls.py

- [ ] L17 `path("captcha/", CaptchaView.as_view(), name="auth-captcha"),`
- [ ] L18 `path("register/", RegisterView.as_view(), name="auth-register"),`
- [ ] L19 `path("login/", LoginView.as_view(), name="auth-login"),`
- [ ] L20 `path("logout/", LogoutView.as_view(), name="auth-logout"),`
- [ ] L21 `path("refresh/", RefreshTokenView.as_view(), name="auth-refresh"),`
- [ ] L22 `path("verify/", VerifyTokenView.as_view(), name="auth-verify"),`
- [ ] L23 `path("me/", MeView.as_view(), name="auth-me"),`
- [ ] L24 `path("forgot-password/", ForgotPasswordView.as_view(), name="auth-forgot-password"),`
- [ ] L25 `path("reset-password/", ResetPasswordView.as_view(), name="auth-reset-password"),`

## backend/apps/audit_logs/urls.py

- [ ] L12 `path("", AuditLogListView.as_view(), name="audit-logs-list"),`
- [ ] L13 `path("summary/", AuditLogSummaryView.as_view(), name="audit-logs-summary"),`
- [ ] L14 `path("<uuid:public_id>/", AuditLogDetailView.as_view(), name="audit-logs-detail"),`

## backend/apps/authority/urls.py

- [ ] L24 `path("dashboard/summary/", AuthorityDashboardSummaryView.as_view(), name="authority-dashboard-summary"),`
- [ ] L25 `path("dashboard/recent/", AuthorityDashboardRecentView.as_view(), name="authority-dashboard-recent"),`
- [ ] L27 `path("complaints/", AuthorityComplaintListView.as_view(), name="authority-complaint-list"),`
- [ ] L28 `path("complaints/<uuid:public_id>/", AuthorityComplaintDetailView.as_view(), name="authority-complaint-detail"),`
- [ ] L29 `path("complaints/<uuid:public_id>/status/", AuthorityStatusUpdateView.as_view(), name="authority-complaint-status"),`
- [ ] L30 `path("complaints/<uuid:public_id>/notes/", AuthorityResolutionNotesView.as_view(), name="authority-complaint-notes"),`
- [ ] L31 `path("complaints/<uuid:public_id>/resolution-image/", AuthorityResolutionImageView.as_view(), name="authority-complaint-resolution-image"),`
- [ ] L32 `path("complaints/<uuid:public_id>/priority/", AuthorityPriorityUpdateView.as_view(), name="authority-complaint-priority"),`
- [ ] L34 `path("analytics/stats/", AuthorityComplaintStatsView.as_view(), name="authority-analytics-stats"),`
- [ ] L35 `path("analytics/department/", AuthorityDepartmentPerformanceView.as_view(), name="authority-analytics-department"),`
- [ ] L36 `path("analytics/priority/", AuthorityPriorityBreakdownView.as_view(), name="authority-analytics-priority"),`
- [ ] L38 `path("notifications/", NotificationListView.as_view(), name="authority-notification-list"),`
- [ ] L39 `path("notifications/unread-count/", NotificationUnreadCountView.as_view(), name="authority-notification-unread-count"),`
- [ ] L40 `path("notifications/mark-read/", NotificationMarkReadView.as_view(), name="authority-notification-mark-read"),`
- [ ] L41 `path("notifications/mark-all-read/", NotificationMarkAllReadView.as_view(), name="authority-notification-mark-all-read"),`

## backend/apps/complaints/urls.py

- [ ] L17 `path("", ComplaintListView.as_view(), name="complaint-list"),`
- [ ] L18 `path("create/", ComplaintCreateView.as_view(), name="complaint-create"),`
- [ ] L19 `path("track/<str:tracking_code>/", ComplaintTrackingView.as_view(), name="complaint-track"),`
- [ ] L20 `path("<uuid:public_id>/", ComplaintDetailView.as_view(), name="complaint-detail"),`
- [ ] L21 `path("<uuid:public_id>/status/", ComplaintStatusUpdateView.as_view(), name="complaint-status-update"),`
- [ ] L22 `path("<uuid:public_id>/assign/", ComplaintAssignView.as_view(), name="complaint-assign"),`
- [ ] L23 `path("<uuid:public_id>/images/", ComplaintImageUploadView.as_view(), name="complaint-image-upload"),`
- [ ] L24 `path("<uuid:public_id>/attachments/", ComplaintAttachmentUploadView.as_view(), name="complaint-attachment-upload"),`
- [ ] L25 `path("<uuid:public_id>/timeline/", ComplaintTimelineView.as_view(), name="complaint-timeline"),`

## backend/apps/departments/urls.py

- [ ] L19 `path("", DepartmentListView.as_view(), name="department-list"),`
- [ ] L20 `path("create/", DepartmentCreateView.as_view(), name="department-create"),`
- [ ] L21 `path("<uuid:public_id>/", DepartmentDetailView.as_view(), name="department-detail"),`
- [ ] L22 `path("<uuid:public_id>/update/", DepartmentUpdateView.as_view(), name="department-update"),`
- [ ] L23 `path("<uuid:public_id>/deactivate/", DepartmentDeactivateView.as_view(), name="department-deactivate"),`
- [ ] L25 `path("<uuid:public_id>/authorities/", DepartmentAuthorityListView.as_view(), name="department-authority-list"),`
- [ ] L26 `path("<uuid:public_id>/authorities/assign/", AssignAuthorityView.as_view(), name="department-authority-assign"),`
- [ ] L27 `path(`
- [ ] L32 `path(`
- [ ] L38 `path("<uuid:public_id>/statistics/", DepartmentStatisticsView.as_view(), name="department-statistics"),`

## backend/apps/feedback/urls.py

- [ ] L15 `path("submit/", SubmitFeedbackView.as_view(), name="feedback-submit"),`
- [ ] L16 `path("my-feedbacks/", CitizenFeedbackListView.as_view(), name="citizen-feedbacks"),`
- [ ] L17 `path("complaint/<uuid:complaint_public_id>/", ComplaintFeedbackDetailView.as_view(), name="complaint-feedback"),`
- [ ] L18 `path("department/<str:category>/stats/", DepartmentFeedbackStatsView.as_view(), name="department-feedback-stats"),`
- [ ] L19 `path("authority/stats/", AuthorityFeedbackStatsView.as_view(), name="authority-feedback-stats"),`
- [ ] L20 `path("authority/feedbacks/", AuthorityFeedbackListView.as_view(), name="authority-feedback-list"),`

## backend/apps/notifications/urls.py

- [ ] L9 `path("", NotificationListView.as_view(), name="notification-list"),`
- [ ] L10 `path("mark-all-read/", NotificationMarkAllReadView.as_view(), name="notification-mark-all-read"),`
- [ ] L11 `path("<uuid:public_id>/mark-read/", NotificationMarkReadView.as_view(), name="notification-mark-read"),`

## backend/apps/users/urls.py

- [ ] L18 `path("profile/citizen/", CitizenProfileView.as_view(), name="user-profile-citizen"),`
- [ ] L19 `path("profile/authority/", AuthorityProfileView.as_view(), name="user-profile-authority"),`
- [ ] L20 `path("profile/admin/", AdminProfileView.as_view(), name="user-profile-admin"),`
- [ ] L22 `path("profile/update/", UpdateProfileView.as_view(), name="user-profile-update"),`
- [ ] L23 `path("profile/upload-image/", UploadProfileImageView.as_view(), name="user-profile-upload-image"),`
- [ ] L25 `path("change-password/", ChangePasswordView.as_view(), name="user-change-password"),`
- [ ] L27 `path("search/", UserSearchView.as_view(), name="user-search"),`
- [ ] L28 `path("create/", AdminUserCreateView.as_view(), name="user-create-admin"),`
- [ ] L29 `path("<uuid:public_id>/", UserDetailView.as_view(), name="user-detail"),`

## backend/config/urls.py

- [ ] L37 `path("media/signed/<str:ticket>", serve_upload, name="hosted-media"),`
- [ ] L38 `path("healthz", lambda request: JsonResponse({"status": "ok"})),`
- [ ] L40 `path("admin/", admin.site.urls),`
- [ ] L43 `path("api/v1/auth/", include("apps.accounts.urls")),`
- [ ] L44 `path("api/v1/users/", include("apps.users.urls")),`
- [ ] L45 `path("api/v1/departments/", include("apps.departments.urls")),`
- [ ] L46 `path("api/v1/complaints/", include("apps.complaints.urls")),`
- [ ] L47 `path("api/v1/notifications/", include("apps.notifications.urls")),`
- [ ] L48 `path("api/v1/authority/", include("apps.authority.urls")),`
- [ ] L49 `path("api/v1/feedback/", include("apps.feedback.urls")),`
- [ ] L50 `path("api/v1/audit-logs/", include("apps.audit_logs.urls")),`
- [ ] L53 `path("api/schema/", SpectacularAPIView.as_view(), name="schema"),`
- [ ] L56 `path("api/docs/", SpectacularSwaggerSplitView.as_view(url_name="schema"), name="swagger-ui"),`
- [ ] L59 `re_path(r"^(?P<path>[^/]+\.(?:png|jpg|jpeg|svg|webp|ico|gif|json|xml|txt))$", root_asset_view),`
- [ ] L62 `re_path(r"^(?!(?:api|admin|media|static|assets|internal)(?:/|$))(?!.*\.[^/]+$)(?P<route>.*)$", react_spa, name="react-spa"),`

## frontend/mobile/src/navigation.ts

- [ ] L4 `export type GuestStackParamList = {`
- [ ] L5 `Landing: undefined;`
- [ ] L6 `Auth: { mode: 'login' | 'register' };`
- [ ] L7 `Track: undefined;`
- [ ] L11 `export type MainTabParamList = {`
- [ ] L12 `Home: undefined;`
- [ ] L13 `Complaints: undefined;`
- [ ] L14 `Report: { category?: string } | undefined;`
- [ ] L15 `Track: { code?: string } | undefined;`
- [ ] L16 `Profile: undefined;`
- [ ] L20 `export type RootStackParamList = {`
- [ ] L21 `Main: NavigatorScreenParams<MainTabParamList> | undefined;`
- [ ] L22 `ComplaintDetails: { publicId: string };`
- [ ] L23 `Notifications: undefined;`
- [ ] L24 `Drafts: undefined;`

## frontend/web/src/routes/AppRoutes.tsx

- [ ] L77 `<Route path="/" element={<Landing />} />`
- [ ] L78 `<Route path="/login" element={<LoginRedirect />} />`
- [ ] L79 `<Route path="/login/citizen" element={<CitizenLogin />} />`
- [ ] L80 `<Route path="/login/authority" element={<AuthorityLogin />} />`
- [ ] L81 `<Route path="/login/superadmin" element={<SuperAdminLogin />} />`
- [ ] L82 `<Route path="/login/admin" element={<SuperAdminLogin />} />`
- [ ] L83 `<Route path="/login/unified" element={<Login />} />`
- [ ] L85 `<Route path="/signup" element={<SignupRedirect />} />`
- [ ] L86 `<Route path="/signup/citizen" element={<CitizenSignup />} />`
- [ ] L87 `<Route path="/signup/authority" element={<StaffAccess />} />`
- [ ] L88 `<Route path="/signup/superadmin" element={<StaffAccess />} />`
- [ ] L89 `<Route path="/signup/admin" element={<StaffAccess />} />`
- [ ] L90 `<Route path="/signup/unified" element={<Navigate to="/signup/citizen" replace />} />`
- [ ] L92 `<Route path="/reset-password" element={<ResetPassword />} />`
- [ ] L93 `<Route path="/forgot-password" element={<ResetPassword />} />`
- [ ] L96 `<Route element={<CitizenLayout />}>`
- [ ] L97 `<Route path="/citizen/submit" element={<SubmitComplaint />} />`
- [ ] L98 `<Route path="/citizen/complaints/new" element={<SubmitComplaint />} />`
- [ ] L99 `<Route path="/citizen/tracking" element={<TrackComplaint />} />`
- [ ] L100 `<Route path="/track" element={<TrackComplaint />} />`
- [ ] L101 `<Route path="/map" element={<MapView />} />`
- [ ] L105 `<Route element={<ProtectedRoute allowedRoles={['CITIZEN', 'SUPER_ADMIN']} />}>`
- [ ] L106 `<Route element={<CitizenLayout />}>`
- [ ] L107 `<Route path="/citizen/dashboard" element={<CitizenDashboard />} />`
- [ ] L108 `<Route path="/citizen/complaints" element={<ComplaintHistory />} />`
- [ ] L109 `<Route path="/citizen/profile" element={<CitizenProfile />} />`
- [ ] L110 `<Route path="/citizen/notifications" element={<CitizenNotifications />} />`
- [ ] L115 `<Route element={<ProtectedRoute allowedRoles={['AUTHORITY', 'SUPER_ADMIN']} />}>`
- [ ] L116 `<Route element={<AuthorityLayout />}>`
- [ ] L117 `<Route path="/authority/dashboard" element={<AuthorityDashboard />} />`
- [ ] L118 `<Route path="/authority/complaints" element={<ComplaintManagement />} />`
- [ ] L119 `<Route path="/authority/analytics" element={<AuthorityAnalytics />} />`
- [ ] L120 `<Route path="/authority/notifications" element={<AuthorityNotifications />} />`
- [ ] L121 `<Route path="/authority/profile" element={<AuthorityProfile />} />`
- [ ] L126 `<Route element={<ProtectedRoute allowedRoles={['SUPER_ADMIN']} />}>`
- [ ] L127 `<Route element={<SuperAdminLayout />}>`
- [ ] L128 `<Route path="/superadmin/dashboard" element={<SuperAdminDashboard />} />`
- [ ] L129 `<Route path="/superadmin/departments" element={<DepartmentManagement />} />`
- [ ] L130 `<Route path="/superadmin/authorities" element={<AuthorityManagement />} />`
- [ ] L131 `<Route path="/superadmin/users" element={<UserManagement />} />`
- [ ] L132 `<Route path="/superadmin/complaints" element={<SystemComplaintManagement />} />`
- [ ] L133 `<Route path="/superadmin/analytics" element={<SystemAnalytics />} />`
- [ ] L137 `<Route path="*" element={<main><h1>Page not found</h1><a href="/">Return home</a></main>} />`

## services/audit/apps/audit_logs/urls.py

- [ ] L12 `path("", AuditLogListView.as_view(), name="audit-logs-list"),`
- [ ] L13 `path("summary/", AuditLogSummaryView.as_view(), name="audit-logs-summary"),`
- [ ] L14 `path("<uuid:public_id>/", AuditLogDetailView.as_view(), name="audit-logs-detail"),`

## services/audit/config/urls.py

- [ ] L7 `path("api/v1/audit-logs/", include("apps.audit_logs.urls")),`
- [ ] L9 `path("internal/audit/", AuditIngestView.as_view(), name="internal-audit-ingest"),`

## services/common/civic_common/urls.py

- [ ] L13 `path("healthz/", healthz, name="healthz"),`
- [ ] L14 `path(f"api/schema/{name}/", SpectacularAPIView.as_view(), name="schema"),`
- [ ] L17 `path(f"api/docs/{name}/", SpectacularSwaggerSplitView.as_view(url_name="schema"), name="swagger-ui"),`

## services/department/apps/departments/internal_urls.py

- [ ] L6 `path("users/assignments/", UserAssignmentsView.as_view(), name="internal-user-assignments"),`
- [ ] L7 `path("users/<uuid:user_id>/categories/", UserCategoriesView.as_view(), name="internal-user-categories"),`
- [ ] L8 `path("categories/<str:category>/officers/", CategoryOfficersView.as_view(), name="internal-category-officers"),`

## services/department/apps/departments/urls.py

- [ ] L19 `path("", DepartmentListView.as_view(), name="department-list"),`
- [ ] L20 `path("create/", DepartmentCreateView.as_view(), name="department-create"),`
- [ ] L21 `path("<uuid:public_id>/", DepartmentDetailView.as_view(), name="department-detail"),`
- [ ] L22 `path("<uuid:public_id>/update/", DepartmentUpdateView.as_view(), name="department-update"),`
- [ ] L23 `path("<uuid:public_id>/deactivate/", DepartmentDeactivateView.as_view(), name="department-deactivate"),`
- [ ] L25 `path("<uuid:public_id>/authorities/", DepartmentAuthorityListView.as_view(), name="department-authority-list"),`
- [ ] L26 `path("<uuid:public_id>/authorities/assign/", AssignAuthorityView.as_view(), name="department-authority-assign"),`
- [ ] L27 `path(`
- [ ] L32 `path(`
- [ ] L38 `path("<uuid:public_id>/statistics/", DepartmentStatisticsView.as_view(), name="department-statistics"),`

## services/department/config/urls.py

- [ ] L6 `path("api/v1/departments/", include("apps.departments.urls")),`
- [ ] L8 `path("internal/", include("apps.departments.internal_urls")),`

## services/gateway/default.conf.template

- [ ] L37 `location /internal/ { return 404; }`
- [ ] L39 `location = /healthz { default_type application/json; return 200 '{"service":"gateway","status":"ok"}'; }`
- [ ] L42 `location /api/v1/auth/           { proxy_pass $identity; }`
- [ ] L43 `location /api/v1/users/          { proxy_pass $identity; }`
- [ ] L44 `location /admin/                 { proxy_pass $identity; }`
- [ ] L45 `location /static/admin/          { proxy_pass $identity; }`
- [ ] L46 `location /media/profile_images/  { proxy_pass $identity; }`
- [ ] L49 `location /api/v1/departments/    { proxy_pass $department; }`
- [ ] L52 `location /api/v1/notifications/            { proxy_pass $notification; }`
- [ ] L53 `location /api/v1/authority/notifications/  { proxy_pass $notification; }`
- [ ] L56 `location /api/v1/complaints/     { proxy_pass $grievance; }`
- [ ] L57 `location /api/v1/feedback/       { proxy_pass $grievance; }`
- [ ] L58 `location /api/v1/authority/      { proxy_pass $grievance; }`
- [ ] L59 `location /media/                 { proxy_pass $grievance; }`
- [ ] L62 `location /api/v1/audit-logs/     { proxy_pass $audit; }`
- [ ] L65 `location ~ ^/api/(docs|schema)/identity/      { proxy_pass $identity; }`
- [ ] L66 `location ~ ^/api/(docs|schema)/department/    { proxy_pass $department; }`
- [ ] L67 `location ~ ^/api/(docs|schema)/grievance/     { proxy_pass $grievance; }`
- [ ] L68 `location ~ ^/api/(docs|schema)/notification/  { proxy_pass $notification; }`
- [ ] L69 `location ~ ^/api/(docs|schema)/audit/         { proxy_pass $audit; }`
- [ ] L70 `location = /api/docs/ { default_type text/html; return 200 '<!doctype html><title>CivicSetu API docs</title><h1>CivicSetu API docs</h1><ul><li><a href="/api/docs/identity/">Identity</a></li><li><a href="/api/docs/department/">Department</a></li><li><a href="/api/docs/grievance/">Grievance</a></li><li><a href="/api/docs/notification/">Notification</a></li><li><a href="/api/docs/audit/">Audit</a></li></ul>'; }`
- [ ] L73 `location /api/ { default_type application/json; return 404 '{"detail":"Not found."}'; }`
- [ ] L80 `location /static/ { alias /usr/share/nginx/html/; }`
- [ ] L82 `location /assets/ {`
- [ ] L88 `location ~* ^/(?!api/|admin/|media/|static/|assets/|internal/).*\.[^/]+$ { try_files $uri =404; }`
- [ ] L89 `location ~ ^/(api|internal|media|assets|static)$ { return 404; }`
- [ ] L90 `location / {`

## services/grievance/apps/authority/urls.py

- [ ] L20 `path("dashboard/summary/", AuthorityDashboardSummaryView.as_view(), name="authority-dashboard-summary"),`
- [ ] L21 `path("dashboard/recent/", AuthorityDashboardRecentView.as_view(), name="authority-dashboard-recent"),`
- [ ] L23 `path("complaints/", AuthorityComplaintListView.as_view(), name="authority-complaint-list"),`
- [ ] L24 `path("complaints/<uuid:public_id>/", AuthorityComplaintDetailView.as_view(), name="authority-complaint-detail"),`
- [ ] L25 `path("complaints/<uuid:public_id>/status/", AuthorityStatusUpdateView.as_view(), name="authority-complaint-status"),`
- [ ] L26 `path("complaints/<uuid:public_id>/notes/", AuthorityResolutionNotesView.as_view(), name="authority-complaint-notes"),`
- [ ] L27 `path("complaints/<uuid:public_id>/resolution-image/", AuthorityResolutionImageView.as_view(), name="authority-complaint-resolution-image"),`
- [ ] L28 `path("complaints/<uuid:public_id>/priority/", AuthorityPriorityUpdateView.as_view(), name="authority-complaint-priority"),`
- [ ] L30 `path("analytics/stats/", AuthorityComplaintStatsView.as_view(), name="authority-analytics-stats"),`
- [ ] L31 `path("analytics/department/", AuthorityDepartmentPerformanceView.as_view(), name="authority-analytics-department"),`
- [ ] L32 `path("analytics/priority/", AuthorityPriorityBreakdownView.as_view(), name="authority-analytics-priority"),`

## services/grievance/apps/complaints/urls.py

- [ ] L17 `path("", ComplaintListView.as_view(), name="complaint-list"),`
- [ ] L18 `path("create/", ComplaintCreateView.as_view(), name="complaint-create"),`
- [ ] L19 `path("track/<str:tracking_code>/", ComplaintTrackingView.as_view(), name="complaint-track"),`
- [ ] L20 `path("<uuid:public_id>/", ComplaintDetailView.as_view(), name="complaint-detail"),`
- [ ] L21 `path("<uuid:public_id>/status/", ComplaintStatusUpdateView.as_view(), name="complaint-status-update"),`
- [ ] L22 `path("<uuid:public_id>/assign/", ComplaintAssignView.as_view(), name="complaint-assign"),`
- [ ] L23 `path("<uuid:public_id>/images/", ComplaintImageUploadView.as_view(), name="complaint-image-upload"),`
- [ ] L24 `path("<uuid:public_id>/attachments/", ComplaintAttachmentUploadView.as_view(), name="complaint-attachment-upload"),`
- [ ] L25 `path("<uuid:public_id>/timeline/", ComplaintTimelineView.as_view(), name="complaint-timeline"),`

## services/grievance/apps/feedback/urls.py

- [ ] L15 `path("submit/", SubmitFeedbackView.as_view(), name="feedback-submit"),`
- [ ] L16 `path("my-feedbacks/", CitizenFeedbackListView.as_view(), name="citizen-feedbacks"),`
- [ ] L17 `path("complaint/<uuid:complaint_public_id>/", ComplaintFeedbackDetailView.as_view(), name="complaint-feedback"),`
- [ ] L18 `path("department/<str:category>/stats/", DepartmentFeedbackStatsView.as_view(), name="department-feedback-stats"),`
- [ ] L19 `path("authority/stats/", AuthorityFeedbackStatsView.as_view(), name="authority-feedback-stats"),`
- [ ] L20 `path("authority/feedbacks/", AuthorityFeedbackListView.as_view(), name="authority-feedback-list"),`

## services/grievance/config/urls.py

- [ ] L8 `path("api/v1/complaints/", include("apps.complaints.urls")),`
- [ ] L9 `path("api/v1/feedback/", include("apps.feedback.urls")),`
- [ ] L11 `path("api/v1/authority/", include("apps.authority.urls")),`
- [ ] L13 `re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),`

## services/identity/apps/accounts/internal_urls.py

- [ ] L6 `path("", UserListView.as_view(), name="internal-user-list"),`
- [ ] L7 `path("lookup/", UserLookupView.as_view(), name="internal-user-lookup"),`
- [ ] L8 `path("guest/", GuestUserView.as_view(), name="internal-user-guest"),`

## services/identity/apps/accounts/urls.py

- [ ] L17 `path("captcha/", CaptchaView.as_view(), name="auth-captcha"),`
- [ ] L18 `path("register/", RegisterView.as_view(), name="auth-register"),`
- [ ] L19 `path("login/", LoginView.as_view(), name="auth-login"),`
- [ ] L20 `path("logout/", LogoutView.as_view(), name="auth-logout"),`
- [ ] L21 `path("refresh/", RefreshTokenView.as_view(), name="auth-refresh"),`
- [ ] L22 `path("verify/", VerifyTokenView.as_view(), name="auth-verify"),`
- [ ] L23 `path("me/", MeView.as_view(), name="auth-me"),`
- [ ] L24 `path("forgot-password/", ForgotPasswordView.as_view(), name="auth-forgot-password"),`
- [ ] L25 `path("reset-password/", ResetPasswordView.as_view(), name="auth-reset-password"),`

## services/identity/apps/users/urls.py

- [ ] L18 `path("profile/citizen/", CitizenProfileView.as_view(), name="user-profile-citizen"),`
- [ ] L19 `path("profile/authority/", AuthorityProfileView.as_view(), name="user-profile-authority"),`
- [ ] L20 `path("profile/admin/", AdminProfileView.as_view(), name="user-profile-admin"),`
- [ ] L22 `path("profile/update/", UpdateProfileView.as_view(), name="user-profile-update"),`
- [ ] L23 `path("profile/upload-image/", UploadProfileImageView.as_view(), name="user-profile-upload-image"),`
- [ ] L25 `path("change-password/", ChangePasswordView.as_view(), name="user-change-password"),`
- [ ] L27 `path("search/", UserSearchView.as_view(), name="user-search"),`
- [ ] L28 `path("create/", AdminUserCreateView.as_view(), name="user-create-admin"),`
- [ ] L29 `path("<uuid:public_id>/", UserDetailView.as_view(), name="user-detail"),`

## services/identity/config/urls.py

- [ ] L9 `path("admin/", admin.site.urls),`
- [ ] L10 `path("api/v1/auth/", include("apps.accounts.urls")),`
- [ ] L11 `path("api/v1/users/", include("apps.users.urls")),`
- [ ] L13 `path("internal/users/", include("apps.accounts.internal_urls")),`
- [ ] L15 `re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),`

## services/notification/apps/notifications/urls.py

- [ ] L10 `path("", NotificationListView.as_view(), name="notification-list"),`
- [ ] L11 `path("mark-all-read/", NotificationMarkAllReadView.as_view(), name="notification-mark-all-read"),`
- [ ] L12 `path("<uuid:public_id>/mark-read/", NotificationMarkReadView.as_view(), name="notification-mark-read"),`

## services/notification/apps/notifications/workspace_urls.py

- [ ] L11 `path("", WorkspaceNotificationListView.as_view(), name="authority-notification-list"),`
- [ ] L12 `path("unread-count/", WorkspaceUnreadCountView.as_view(), name="authority-notification-unread-count"),`
- [ ] L13 `path("mark-read/", WorkspaceMarkReadView.as_view(), name="authority-notification-mark-read"),`
- [ ] L14 `path("mark-all-read/", WorkspaceMarkAllReadView.as_view(), name="authority-notification-mark-all-read"),`

## services/notification/config/urls.py

- [ ] L8 `path("api/v1/notifications/", include("apps.notifications.urls")),`
- [ ] L9 `path("api/v1/authority/notifications/", include("apps.notifications.workspace_urls")),`
- [ ] L11 `path("internal/notifications/", NotificationIngestView.as_view(), name="internal-notification-ingest"),`

## Candidate changes

- [x] GET /readyz checks the Django database. GET /healthz remains a liveness probe. See backend/apps/core/test_release.py.
- [x] The public status and timeline keep the existing URL shapes. Legacy IDs remain accepted. Free text restrictions are documented in the security review.
- [x] /testing.html#privacy and /testing.html#terms resolve to a testing notice when approved document URLs are missing. Browser automation checked the two href values.
- [ ] Verify provider status codes, private nested URLs and deep links on staging. The SPA wildcard can send HTTP 200 for an unknown path.
- See ../../backend/schema.yml for HTTP operations, parameters and payloads. Django admin registrations remain behind /admin/. The gateway has its own liveness route and does not implement the monolith database probe.
