import React, { useEffect, useState } from 'react';
import { useNavigate, Link, useSearchParams } from 'react-router-dom';
import { authAPI } from '../services/api';
import { setAuth } from '../services/auth';

function Login() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const [form, setForm] = useState({ email: '', password: '' });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [showPwd, setShowPwd] = useState(false);
  const [rememberMe, setRememberMe] = useState(false);
  const [demoAccounts, setDemoAccounts] = useState([]);
  const [demoLoading, setDemoLoading] = useState('');
  const [demoChecking, setDemoChecking] = useState(true);

  useEffect(() => {
    // The free backend sleeps when idle, so the first demo-config call can
    // fail or time out while it wakes. Retry with backoff (~2 min total)
    // instead of hiding the demo buttons until a manual reload.
    let cancelled = false;
    let timer;
    const delays = [3000, 5000, 8000, 12000, 20000, 30000, 30000];
    const attempt = (i) => {
      authAPI.demoConfig()
        .then((res) => {
          if (cancelled) return;
          if (res.data?.demoEnabled) setDemoAccounts(res.data.accounts || []);
          setDemoChecking(false);
        })
        .catch(() => {
          if (cancelled) return;
          if (i < delays.length) timer = setTimeout(() => attempt(i + 1), delays[i]);
          else setDemoChecking(false);
        });
    };
    attempt(0);
    return () => { cancelled = true; clearTimeout(timer); };
  }, []);

  const handleDemoLogin = async (role) => {
    setDemoLoading(role); setError('');
    try {
      const res = await authAPI.demoLogin(role);
      setAuth(res.data.token, res.data.user);
      navigate(role === 'student' ? '/assignments' : role === 'staff' ? '/staff' : '/admin/dashboard');
    } catch (err) {
      setError(err.response?.data?.error || 'Demo login failed. Please try again.');
    } finally { setDemoLoading(''); }
  };

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await authAPI.login({ ...form, remember_me: rememberMe });
      setAuth(res.data.token, { ...res.data.student, role: 'student' }, rememberMe);
      // Return to the page the user originally wanted (e.g. /codearena),
      // falling back to Assignments (the student journey entry). Only
      // internal paths are honored; retired student URLs redirect there.
      let redirect = searchParams.get('redirect');
      if (!redirect) {
        try { redirect = sessionStorage.getItem('redirect_after_login'); } catch (e) { redirect = null; }
      }
      try { sessionStorage.removeItem('redirect_after_login'); } catch (e) { /* ignore */ }
      if (redirect && redirect.startsWith('/') && !redirect.startsWith('//') && redirect !== '/login') {
        navigate(redirect);
      } else {
        navigate('/assignments');
      }
    } catch (err) {
      // No response at all usually means the backend server is not
      // running/reachable - say so instead of blaming the credentials.
      setError(err.response?.data?.error
        || 'Cannot connect to the server. Please make sure LASAK EDU backend is running, then try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-vh-100 d-flex position-relative overflow-hidden" style={{ background: '#F8FAFC' }}>
      <div className="container-fluid position-relative" style={{ zIndex: 1 }}>
        <div className="row min-vh-100 align-items-center justify-content-center">
          <div className="col-lg-4 d-flex align-items-center justify-content-center p-4" style={{ animation: 'scaleIn 0.6s ease-out' }}>
            <div className="p-4 p-xl-5" style={{ width: 420, maxWidth: '100%', background: '#FFFFFF', borderRadius: 16, border: '1px solid #E2E8F0', boxShadow: '0 1px 3px rgba(15,23,42,0.06), 0 12px 32px rgba(15,23,42,0.06)' }}>
              <div className="text-center mb-4">
                <img src="/assets/lasak-logo.svg" alt="LASAK EDU logo" style={{ width: 56, height: 'auto', borderRadius: 14, objectFit: 'contain', margin: '0 auto 14px', display: 'block', boxShadow: '0 4px 14px rgba(37,99,235,0.18)' }} />
                <h4 className="fw-bold mb-1" style={{ fontSize: 22, color: '#0F172A' }}>Welcome Back</h4>
                <p className="mb-0" style={{ fontSize: 14, color: '#64748B' }}>Sign in to continue your learning journey</p>
              </div>

              {error && (
                <div className="alert d-flex align-items-center gap-2 mb-4" style={{ background: '#FEF2F2', border: '1px solid #FECACA', borderRadius: 12, color: '#B91C1C', padding: '12px 16px', fontSize: 13 }}>
                  <i className="bi bi-exclamation-circle"></i>
                  <span>{error}</span>
                </div>
              )}

              <form onSubmit={handleSubmit}>
                <div className="mb-3">
                  <label className="form-label small fw-medium mb-1" style={{ color: '#334155' }}>Email Address</label>
                  <div className="input-group">
                    <span className="input-group-text" style={{ background: '#F8FAFC', border: '1px solid #E2E8F0', borderRight: 'none', borderRadius: '12px 0 0 12px', color: '#64748B' }}>
                      <i className="bi bi-envelope"></i>
                    </span>
                    <input type="email" name="email" className="form-control" value={form.email} onChange={handleChange} required placeholder="Enter your email"
                      style={{ background: '#FFFFFF', border: '1px solid #E2E8F0', borderLeft: 'none', borderRadius: '0 12px 12px 0', color: '#0F172A', padding: '12px 16px', fontSize: 14 }} />
                  </div>
                </div>
                <div className="mb-3">
                  <label className="form-label small fw-medium mb-1" style={{ color: '#334155' }}>Password</label>
                  <div className="input-group">
                    <span className="input-group-text" style={{ background: '#F8FAFC', border: '1px solid #E2E8F0', borderRight: 'none', borderRadius: '12px 0 0 12px', color: '#64748B' }}>
                      <i className="bi bi-lock"></i>
                    </span>
                    <input type={showPwd ? 'text' : 'password'} name="password" className="form-control" value={form.password} onChange={handleChange} required placeholder="Enter your password"
                      style={{ background: '#FFFFFF', border: '1px solid #E2E8F0', borderLeft: 'none', borderRadius: '0 12px 12px 0', color: '#0F172A', padding: '12px 16px', fontSize: 14 }} />
                    <button type="button" onClick={() => setShowPwd(!showPwd)} className="btn" style={{ background: '#FFFFFF', border: '1px solid #E2E8F0', borderLeft: 'none', borderRadius: '0 12px 12px 0', color: '#64748B', padding: '12px 16px' }}>
                      <i className={`bi ${showPwd ? 'bi-eye-slash' : 'bi-eye'}`}></i>
                    </button>
                  </div>
                </div>
                <div className="d-flex justify-content-between align-items-center mb-4">
                  <div className="form-check">
                    <input type="checkbox" className="form-check-input" id="rememberMe" checked={rememberMe} onChange={() => setRememberMe(!rememberMe)}
                      style={{ cursor: 'pointer' }} />
                    <label className="form-check-label" htmlFor="rememberMe" style={{ fontSize: 13, cursor: 'pointer', color: '#475569' }}>Remember me</label>
                  </div>
                  <Link to="/forgot-password" className="text-decoration-none" style={{ color: '#2563EB', fontSize: 13 }}>Forgot Password?</Link>
                </div>
                <button type="submit" className="btn w-100 py-2 fw-bold" disabled={loading}
                  style={{ background: '#2563EB', border: 'none', borderRadius: 12, color: '#fff', fontSize: 15, padding: '12px', boxShadow: '0 4px 14px rgba(37,99,235,0.25)' }}>
                  {loading ? (
                    <span className="d-flex align-items-center justify-content-center gap-2">
                      <span className="spinner-border spinner-border-sm"></span> Signing in...
                    </span>
                  ) : 'Sign In'}
                </button>
              </form>

              {demoChecking && demoAccounts.length === 0 && (
                <div className="mt-4 p-3 text-center" style={{ background: '#EEF2FF', border: '1px solid #C7D2FE', borderRadius: 12 }}>
                  <span className="spinner-border spinner-border-sm me-2" style={{ color: '#4F46E5' }}></span>
                  <span style={{ fontSize: 13, color: '#3730A3' }}>Waking up the demo server… one-tap demo login will appear here, no reload needed.</span>
                </div>
              )}

              {demoAccounts.length > 0 && (
                <div className="mt-4 p-3" style={{ background: '#EEF2FF', border: '1px solid #C7D2FE', borderRadius: 12 }}>
                  <p className="text-center mb-2" style={{ fontSize: 13, fontWeight: 600, color: '#3730A3' }}>
                    Try LASAK EDU instantly — demo accounts
                  </p>
                  <div className="d-flex gap-2">
                    {demoAccounts.map((a) => (
                      <button key={a.role} type="button" disabled={Boolean(demoLoading)}
                        onClick={() => handleDemoLogin(a.role)}
                        className="btn flex-fill fw-semibold"
                        style={{ background: '#4F46E5', color: '#fff', borderRadius: 10, fontSize: 13, padding: '10px 4px' }}>
                        {demoLoading === a.role ? 'Signing in…' : a.label.replace('Demo ', '')}
                      </button>
                    ))}
                  </div>
                  <p className="text-center mb-0 mt-2" style={{ fontSize: 12, color: '#475569' }}>
                    Demo Student: all 18 modules unlocked for testing. Demo data only — progress may reset.
                  </p>
                </div>
              )}

              <div className="text-center mt-4">
                <span style={{ color: '#64748B', fontSize: 14 }}>New to LASAK EDU? </span>
                <Link to="/register" style={{ color: '#2563EB', textDecoration: 'none', fontSize: 14 }}>
                  <strong>Create New Account</strong>
                </Link>
              </div>
              <div className="text-center mt-2">
                <Link to="/college-admin/login" style={{ color: '#64748B', textDecoration: 'none', fontSize: 13 }}>
                  <i className="bi bi-bank me-1"></i>College Admin Login
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default Login;
