import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { DraftingCompass, Loader2 } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import BackendSwitcher from '../components/BackendSwitcher'
import { ErrorBanner } from '../components/Feedback'

export default function LoginPage() {
  const { user, login, register, error } = useAuth()
  const navigate = useNavigate()
  const [mode, setMode] = useState('login') // 'login' | 'register'
  const [form, setForm] = useState({ name: '', email: '', password: '', role: 'member' })
  const [submitting, setSubmitting] = useState(false)

  if (user) return <Navigate to="/" replace />

  const update = (field) => (e) => setForm((f) => ({ ...f, [field]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    const ok =
      mode === 'login'
        ? await login(form.email, form.password)
        : await register(form.name, form.email, form.password, form.role)
    setSubmitting(false)
    if (ok) navigate('/')
  }

  return (
    <div className="min-h-screen flex items-center justify-center px-4">
      <div className="w-full max-w-sm bp-fade-in">
        <div className="flex flex-col items-center mb-8 text-center">
          <DraftingCompass size={32} className="text-bp-accent mb-3" />
          <h1 className="font-display font-semibold text-2xl tracking-tight">Blueprint</h1>
          <p className="text-bp-muted text-sm mt-1">Task management, drafted properly.</p>
        </div>

        <div className="bp-card p-6">
          <div className="flex mb-5 border border-bp-ink/15 rounded-sm overflow-hidden text-sm font-mono uppercase tracking-wide">
            <button
              type="button"
              onClick={() => setMode('login')}
              className={`flex-1 py-2 transition-colors ${mode === 'login' ? 'bg-bp-ink text-bp-paper' : 'text-bp-ink/60 hover:bg-bp-ink/5'}`}
            >
              Sign in
            </button>
            <button
              type="button"
              onClick={() => setMode('register')}
              className={`flex-1 py-2 transition-colors ${mode === 'register' ? 'bg-bp-ink text-bp-paper' : 'text-bp-ink/60 hover:bg-bp-ink/5'}`}
            >
              Register
            </button>
          </div>

          <ErrorBanner message={error} />

          <form onSubmit={handleSubmit} className="space-y-3">
            {mode === 'register' && (
              <div>
                <label className="block text-xs font-mono uppercase tracking-wide text-bp-ink/60 mb-1">Name</label>
                <input
                  required
                  value={form.name}
                  onChange={update('name')}
                  className="w-full px-3 py-2 border border-bp-ink/20 rounded-sm bg-white text-bp-ink text-sm focus:border-bp-accent outline-none"
                  placeholder="Ada Lovelace"
                />
              </div>
            )}
            <div>
              <label className="block text-xs font-mono uppercase tracking-wide text-bp-ink/60 mb-1">Email</label>
              <input
                required
                type="email"
                value={form.email}
                onChange={update('email')}
                className="w-full px-3 py-2 border border-bp-ink/20 rounded-sm bg-white text-bp-ink text-sm focus:border-bp-accent outline-none"
                placeholder="you@example.com"
              />
            </div>
            <div>
              <label className="block text-xs font-mono uppercase tracking-wide text-bp-ink/60 mb-1">Password</label>
              <input
                required
                type="password"
                minLength={8}
                value={form.password}
                onChange={update('password')}
                className="w-full px-3 py-2 border border-bp-ink/20 rounded-sm bg-white text-bp-ink text-sm focus:border-bp-accent outline-none"
                placeholder="At least 8 characters"
              />
            </div>

            {mode === 'register' && (
              <div>
                <label className="block text-xs font-mono uppercase tracking-wide text-bp-ink/60 mb-1">Account type</label>
                <select
                  value={form.role}
                  onChange={update('role')}
                  className="w-full px-3 py-2 border border-bp-ink/20 rounded-sm bg-white text-bp-ink text-sm focus:border-bp-accent outline-none"
                >
                  <option value="member">Member</option>
                  <option value="admin">Admin</option>
                </select>
                <p className="text-[11px] text-bp-ink/40 mt-1">
                  Demo only — a real system would never let signup choose admin.
                </p>
              </div>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="w-full flex items-center justify-center gap-2 bg-bp-accent hover:bg-bp-accentDim text-white font-medium py-2.5 rounded-sm transition-colors disabled:opacity-60 mt-2"
            >
              {submitting && <Loader2 size={15} className="animate-spin" />}
              {mode === 'login' ? 'Sign in' : 'Create account'}
            </button>
          </form>
        </div>

        <div className="flex justify-center mt-5">
          <BackendSwitcher />
        </div>
      </div>
    </div>
  )
}
