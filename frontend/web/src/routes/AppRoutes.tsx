const StaffAccess = React.lazy(() => import('../pages/StaffAccess'));
import React from 'react';
import { Routes, Route, Navigate, useSearchParams } from 'react-router-dom';

// Layouts
const CitizenLayout = React.lazy(() => import('../layouts/CitizenLayout/CitizenLayout'));
const AuthorityLayout = React.lazy(() => import('../layouts/AuthorityLayout/AuthorityLayout'));
const SuperAdminLayout = React.lazy(() => import('../layouts/SuperAdminLayout/SuperAdminLayout'));

// Protection
import ProtectedRoute from './ProtectedRoute';

// Public Auth & Landing Pages
const Landing = React.lazy(() => import('../pages/Landing'));
const Login = React.lazy(() => import('../pages/Login'));
const CitizenLogin = React.lazy(() => import('../pages/CitizenLogin'));
const AuthorityLogin = React.lazy(() => import('../pages/AuthorityLogin'));
const SuperAdminLogin = React.lazy(() => import('../pages/SuperAdminLogin'));
const CitizenSignup = React.lazy(() => import('../pages/CitizenSignup'));


const ResetPassword = React.lazy(() => import('../pages/ResetPassword'));
const MapView = React.lazy(() => import('../pages/MapView'));

// Citizen Pages
const CitizenDashboard = React.lazy(() => import('../pages/citizen/CitizenDashboard'));
const SubmitComplaint = React.lazy(() => import('../pages/citizen/SubmitComplaint'));
const ComplaintHistory = React.lazy(() => import('../pages/citizen/ComplaintHistory'));
const TrackComplaint = React.lazy(() => import('../pages/citizen/TrackComplaint'));
const CitizenProfile = React.lazy(() => import('../pages/citizen/CitizenProfile'));
const CitizenNotifications = React.lazy(() => import('../pages/citizen/CitizenNotifications'));

// Authority Pages
const AuthorityDashboard = React.lazy(() => import('../pages/authority/AuthorityDashboard'));
const ComplaintManagement = React.lazy(() => import('../pages/authority/ComplaintManagement'));
const AuthorityAnalytics = React.lazy(() => import('../pages/authority/AuthorityAnalytics'));
const AuthorityNotifications = React.lazy(() => import('../pages/authority/AuthorityNotifications'));
const AuthorityProfile = React.lazy(() => import('../pages/authority/AuthorityProfile'));

// Super Admin Pages
const SuperAdminDashboard = React.lazy(() => import('../pages/superadmin/SuperAdminDashboard'));
const DepartmentManagement = React.lazy(() => import('../pages/superadmin/DepartmentManagement'));
const AuthorityManagement = React.lazy(() => import('../pages/superadmin/AuthorityManagement'));
const UserManagement = React.lazy(() => import('../pages/superadmin/UserManagement'));
const SystemComplaintManagement = React.lazy(() => import('../pages/superadmin/SystemComplaintManagement'));
const SystemAnalytics = React.lazy(() => import('../pages/superadmin/SystemAnalytics'));

const LoginRedirect: React.FC = () => {
  const [params] = useSearchParams();
  const role = (params.get('role') || '').toLowerCase();
  if (role === 'authority' || role === 'officer' || role === 'municipal') {
    return <Navigate to="/login/authority" replace />;
  }
  if (role === 'superadmin' || role === 'admin') {
    return <Navigate to="/login/superadmin" replace />;
  }
  return <Navigate to="/login/citizen" replace />;
};

const SignupRedirect: React.FC = () => {
  const [params] = useSearchParams();
  const role = (params.get('role') || '').toLowerCase();
  if (role === 'authority' || role === 'officer' || role === 'municipal') {
    return <Navigate to="/signup/authority" replace />;
  }
  if (role === 'superadmin' || role === 'admin') {
    return <Navigate to="/signup/superadmin" replace />;
  }
  return <Navigate to="/signup/citizen" replace />;
};

export const AppRoutes: React.FC = () => {
  return (
    <React.Suspense fallback={<p role="status">Loading…</p>}>
    <Routes>
      {/* Public Pages */}
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<LoginRedirect />} />
      <Route path="/login/citizen" element={<CitizenLogin />} />
      <Route path="/login/authority" element={<AuthorityLogin />} />
      <Route path="/login/superadmin" element={<SuperAdminLogin />} />
      <Route path="/login/admin" element={<SuperAdminLogin />} />
      <Route path="/login/unified" element={<Login />} />

      <Route path="/signup" element={<SignupRedirect />} />
      <Route path="/signup/citizen" element={<CitizenSignup />} />
      <Route path="/signup/authority" element={<StaffAccess />} />
      <Route path="/signup/superadmin" element={<StaffAccess />} />
      <Route path="/signup/admin" element={<StaffAccess />} />
      <Route path="/signup/unified" element={<Navigate to="/signup/citizen" replace />} />

      <Route path="/reset-password" element={<ResetPassword />} />
      <Route path="/forgot-password" element={<ResetPassword />} />

      {/* Public Grievance Submission & Tracking (Anonymous & Registered Citizens) */}
      <Route element={<CitizenLayout />}>
        <Route path="/citizen/submit" element={<SubmitComplaint />} />
        <Route path="/citizen/complaints/new" element={<SubmitComplaint />} />
        <Route path="/citizen/tracking" element={<TrackComplaint />} />
        <Route path="/track" element={<TrackComplaint />} />
        <Route path="/map" element={<MapView />} />
      </Route>

      {/* Citizen Protected Module */}
      <Route element={<ProtectedRoute allowedRoles={['CITIZEN', 'SUPER_ADMIN']} />}>
        <Route element={<CitizenLayout />}>
          <Route path="/citizen/dashboard" element={<CitizenDashboard />} />
          <Route path="/citizen/complaints" element={<ComplaintHistory />} />
          <Route path="/citizen/profile" element={<CitizenProfile />} />
          <Route path="/citizen/notifications" element={<CitizenNotifications />} />
        </Route>
      </Route>

      {/* Authority Protected Module */}
      <Route element={<ProtectedRoute allowedRoles={['AUTHORITY', 'SUPER_ADMIN']} />}>
        <Route element={<AuthorityLayout />}>
          <Route path="/authority/dashboard" element={<AuthorityDashboard />} />
          <Route path="/authority/complaints" element={<ComplaintManagement />} />
          <Route path="/authority/analytics" element={<AuthorityAnalytics />} />
          <Route path="/authority/notifications" element={<AuthorityNotifications />} />
          <Route path="/authority/profile" element={<AuthorityProfile />} />
        </Route>
      </Route>

      {/* Super Admin Protected Module */}
      <Route element={<ProtectedRoute allowedRoles={['SUPER_ADMIN']} />}>
        <Route element={<SuperAdminLayout />}>
          <Route path="/superadmin/dashboard" element={<SuperAdminDashboard />} />
          <Route path="/superadmin/departments" element={<DepartmentManagement />} />
          <Route path="/superadmin/authorities" element={<AuthorityManagement />} />
          <Route path="/superadmin/users" element={<UserManagement />} />
          <Route path="/superadmin/complaints" element={<SystemComplaintManagement />} />
          <Route path="/superadmin/analytics" element={<SystemAnalytics />} />
        </Route>
      </Route>

      <Route path="*" element={<main><h1>Page not found</h1><a href="/">Return home</a></main>} />
    </Routes>
    </React.Suspense>
  );
};

export default AppRoutes;
