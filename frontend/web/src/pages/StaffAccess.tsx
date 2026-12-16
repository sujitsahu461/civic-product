import { Link, useLocation } from 'react-router-dom';

export default function StaffAccess() {
  const officer = useLocation().pathname.endsWith('/authority');
  return (
    <main style={{ maxWidth: 560, margin: '10vh auto', padding: 24 }}>
      <h1>{officer ? 'Officer' : 'Administrator'} access</h1>
      <p>Contact your municipal administrator to create your staff account.</p>
      <Link to={officer ? '/login/authority' : '/login/superadmin'}>Staff sign in</Link>
      <p><Link to="/signup/citizen">Create a citizen account</Link></p>
    </main>
  );
}
