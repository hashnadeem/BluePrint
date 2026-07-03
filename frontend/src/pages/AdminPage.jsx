import { useEffect, useState } from 'react'
import { ShieldCheck, Users, FolderKanban, ListChecks, ScrollText, Trash2 } from 'lucide-react'
import { adminApi } from '../api/endpoints'
import { Spinner, ErrorBanner, EmptyState } from '../components/Feedback'

export default function AdminPage() {
  const [summary, setSummary] = useState(null)
  const [users, setUsers] = useState([])
  const [auditLog, setAuditLog] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const load = async () => {
    setLoading(true)
    setError(null)
    try {
      const [s, u, a] = await Promise.all([adminApi.summary(), adminApi.users(), adminApi.auditLog()])
      setSummary(s.data.data)
      setUsers(u.data.data)
      setAuditLog(a.data.data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const deleteUser = async (id) => {
    if (!confirm('Delete this user? This cannot be undone.')) return
    await adminApi.deleteUser(id)
    load()
  }

  if (loading) return <Spinner label="Loading admin panel" />

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-8">
      <div className="flex items-center gap-2 mb-1">
        <ShieldCheck size={20} className="text-bp-accent" />
        <h1 className="font-display font-semibold text-2xl text-bp-text">Admin</h1>
      </div>
      <p className="text-bp-muted text-sm mb-6">Every route on this page requires an admin-role JWT — try it without one and you'll get a 403.</p>

      <ErrorBanner message={error} />

      {summary && (
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 mb-8">
          <StatCard icon={<Users size={15} />} label="Users" value={summary.total_users} />
          <StatCard icon={<FolderKanban size={15} />} label="Projects" value={summary.total_projects} />
          <StatCard icon={<ListChecks size={15} />} label="Tasks" value={summary.total_tasks} />
        </div>
      )}

      <div className="grid sm:grid-cols-2 gap-6">
        <div>
          <h2 className="font-mono text-xs uppercase tracking-wide text-bp-muted mb-3 flex items-center gap-1.5">
            <Users size={13} /> All users
          </h2>
          <div className="bp-card divide-y divide-bp-ink/10">
            {users.map((u) => (
              <div key={u.id} className="flex items-center justify-between px-4 py-2.5">
                <div>
                  <p className="text-sm font-medium text-bp-ink">{u.name}</p>
                  <p className="text-xs text-bp-ink/50 font-mono">{u.email} · {u.role}</p>
                </div>
                <button onClick={() => deleteUser(u.id)} aria-label={`Delete ${u.name}`} className="text-bp-ink/30 hover:text-bp-danger transition-colors">
                  <Trash2 size={14} />
                </button>
              </div>
            ))}
          </div>
        </div>

        <div>
          <h2 className="font-mono text-xs uppercase tracking-wide text-bp-muted mb-3 flex items-center gap-1.5">
            <ScrollText size={13} /> Audit log (last 50)
          </h2>
          {auditLog.length === 0 ? (
            <EmptyState title="No activity yet" description="Create or edit a task to generate an audit entry." />
          ) : (
            <div className="bp-card divide-y divide-bp-ink/10 max-h-96 overflow-y-auto">
              {auditLog.map((entry, i) => (
                <div key={i} className="px-4 py-2.5 text-xs font-mono">
                  <div className="flex justify-between text-bp-ink/40 mb-0.5">
                    <span className="uppercase">{entry.action} · {entry.entity_type}#{entry.entity_id}</span>
                  </div>
                  <div className="text-bp-ink/70">{new Date(entry.timestamp).toLocaleString()}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

function StatCard({ icon, label, value }) {
  return (
    <div className="bp-card p-4">
      <div className="flex items-center gap-1.5 text-[10px] font-mono uppercase tracking-wide text-bp-ink/50 mb-1">
        {icon} {label}
      </div>
      <div className="font-display font-semibold text-2xl text-bp-ink">{value}</div>
    </div>
  )
}
