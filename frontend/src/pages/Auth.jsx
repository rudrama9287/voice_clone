import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function AuthLayout({ title, subtitle, children }) {
  return (
    <div className="min-h-screen bg-studio-bg flex items-center justify-center px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="w-14 h-14 rounded-2xl bg-studio-accent/20 border border-studio-accent/30 flex items-center justify-center mx-auto mb-5">
            <svg className="w-7 h-7 text-studio-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
              <path strokeLinecap="round" strokeLinejoin="round" d="M9.348 14.651a3.75 3.75 0 010-5.303m5.304 0a3.75 3.75 0 010 5.303m-7.425 2.122a6.75 6.75 0 010-9.546m9.546 0a6.75 6.75 0 010 9.546M5.106 18.894c-3.808-3.808-3.808-9.98 0-13.789m13.788 0c3.808 3.808 3.808 9.981 0 13.79M12 12h.008v.007H12V12zm.375 0a.375.375 0 11-.75 0 .375.375 0 01.75 0z" />
            </svg>
          </div>
          <h1 className="text-2xl font-semibold text-studio-text">{title}</h1>
          <p className="text-sm text-studio-muted mt-1">{subtitle}</p>
        </div>
        <div className="card p-8">{children}</div>
      </div>
    </div>
  )
}

export function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { login } = useAuth()
  const navigate = useNavigate()

  async function submit(e) {
    e.preventDefault(); setError(''); setLoading(true)
    try { await login(email, password); navigate('/') }
    catch (err) { setError(err.response?.data?.detail || 'Login failed') }
    finally { setLoading(false) }
  }

  return (
    <AuthLayout title="AI Voice Studio" subtitle="Sign in to your account">
      <form onSubmit={submit} className="space-y-4">
        {error && <div className="p-3 rounded-xl bg-red-950/40 border border-red-800/40 text-sm text-red-400">{error}</div>}
        <div><label className="label">Email</label><input className="input" type="email" placeholder="you@example.com" value={email} onChange={e => setEmail(e.target.value)} required /></div>
        <div><label className="label">Password</label><input className="input" type="password" placeholder="••••••••" value={password} onChange={e => setPassword(e.target.value)} required /></div>
        <button type="submit" disabled={loading} className="btn-primary w-full justify-center py-3 mt-2">
          {loading ? 'Signing in…' : 'Sign in'}
        </button>
      </form>
      <p className="text-center text-sm text-studio-muted mt-5">
        No account? <Link to="/register" className="text-studio-accent2 hover:underline">Create one</Link>
      </p>
    </AuthLayout>
  )
}

export function Register() {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { register } = useAuth()
  const navigate = useNavigate()

  async function submit(e) {
    e.preventDefault(); setError(''); setLoading(true)
    if (password.length < 6) { setError('Password must be at least 6 characters'); setLoading(false); return }
    try { await register(name, email, password); navigate('/') }
    catch (err) { setError(err.response?.data?.detail || 'Registration failed') }
    finally { setLoading(false) }
  }

  return (
    <AuthLayout title="Create account" subtitle="Start cloning voices today">
      <form onSubmit={submit} className="space-y-4">
        {error && <div className="p-3 rounded-xl bg-red-950/40 border border-red-800/40 text-sm text-red-400">{error}</div>}
        <div><label className="label">Full Name</label><input className="input" placeholder="Your name" value={name} onChange={e => setName(e.target.value)} required /></div>
        <div><label className="label">Email</label><input className="input" type="email" placeholder="you@example.com" value={email} onChange={e => setEmail(e.target.value)} required /></div>
        <div><label className="label">Password</label><input className="input" type="password" placeholder="Min 6 characters" value={password} onChange={e => setPassword(e.target.value)} required /></div>
        <button type="submit" disabled={loading} className="btn-primary w-full justify-center py-3 mt-2">
          {loading ? 'Creating account…' : 'Create account'}
        </button>
      </form>
      <p className="text-center text-sm text-studio-muted mt-5">
        Already registered? <Link to="/login" className="text-studio-accent2 hover:underline">Sign in</Link>
      </p>
    </AuthLayout>
  )
}
