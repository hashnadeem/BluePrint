import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Plus, FolderKanban, ArrowRight } from 'lucide-react'
import { projectsApi } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import { Spinner, EmptyState, ErrorBanner } from '../components/Feedback'
import Modal from '../components/Modal'

export default function DashboardPage() {
  const { user } = useAuth()
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [showCreate, setShowCreate] = useState(false)
  const [search, setSearch] = useState('')

  const load = async (searchTerm = '') => {
    setLoading(true)
    setError(null)
    try {
      const res = await projectsApi.list({ search: searchTerm || undefined, page_size: 50 })
      setProjects(res.data.data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const handleSearch = (e) => {
    e.preventDefault()
    load(search)
  }

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8">
      <div className="flex items-center justify-between mb-6 gap-4 flex-wrap">
        <div>
          <h1 className="font-display font-semibold text-2xl text-bp-text">Projects</h1>
          <p className="text-bp-muted text-sm mt-1">Everything currently on the board, {user?.name?.split(' ')[0]}.</p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="flex items-center gap-2 bg-bp-accent hover:bg-bp-accentDim text-white text-sm font-medium px-4 py-2 rounded-sm transition-colors"
        >
          <Plus size={16} /> New project
        </button>
      </div>

      <form onSubmit={handleSearch} className="mb-6">
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search projects by name..."
          className="w-full sm:w-80 px-3 py-2 bg-bp-panel border border-bp-line rounded-sm text-sm text-bp-text placeholder:text-bp-muted focus:border-bp-accent outline-none"
        />
      </form>

      <ErrorBanner message={error} />

      {loading ? (
        <Spinner label="Loading projects" />
      ) : projects.length === 0 ? (
        <EmptyState
          title="No projects yet"
          description="Start by creating your first project — tasks, tags, and reports all live inside one."
          action={
            <button
              onClick={() => setShowCreate(true)}
              className="mt-3 text-bp-accent text-sm font-medium hover:underline"
            >
              Create a project
            </button>
          }
        />
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {projects.map((p) => (
            <Link key={p.id} to={`/projects/${p.id}`} className="bp-card p-5 group hover:-translate-y-0.5 transition-transform">
              <div className="flex items-start justify-between mb-3">
                <FolderKanban size={20} className="text-bp-accent" />
                <span className="bp-stamp border-bp-ink/20 text-bp-ink/50 bg-transparent">{p.status}</span>
              </div>
              <h3 className="font-display font-semibold text-bp-ink mb-1">{p.name}</h3>
              <p className="text-bp-ink/50 text-sm line-clamp-2 mb-4 min-h-[2.5rem]">{p.description || 'No description.'}</p>
              <div className="flex items-center justify-between text-xs font-mono text-bp-ink/40">
                <span>{p.task_count} task{p.task_count === 1 ? '' : 's'}</span>
                <span className="flex items-center gap-1 text-bp-accent opacity-0 group-hover:opacity-100 transition-opacity">
                  Open <ArrowRight size={12} />
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}

      {showCreate && (
        <CreateProjectModal
          ownerId={user.id}
          onClose={() => setShowCreate(false)}
          onCreated={() => { setShowCreate(false); load(search) }}
        />
      )}
    </div>
  )
}

function CreateProjectModal({ ownerId, onClose, onCreated }) {
  const [form, setForm] = useState({ name: '', description: '' })
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState(null)

  const submit = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    setError(null)
    try {
      await projectsApi.create({ ...form, owner_id: ownerId })
      onCreated()
    } catch (err) {
      setError(err.errors ? Object.values(err.errors).flat().join(' ') : err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Modal title="New project" onClose={onClose}>
      <ErrorBanner message={error} />
      <form onSubmit={submit} className="space-y-3">
        <div>
          <label className="block text-xs font-mono uppercase tracking-wide text-bp-ink/60 mb-1">Name</label>
          <input
            required
            autoFocus
            value={form.name}
            onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
            className="w-full px-3 py-2 border border-bp-ink/20 rounded-sm bg-white text-bp-ink text-sm focus:border-bp-accent outline-none"
          />
        </div>
        <div>
          <label className="block text-xs font-mono uppercase tracking-wide text-bp-ink/60 mb-1">Description</label>
          <textarea
            rows={3}
            value={form.description}
            onChange={(e) => setForm((f) => ({ ...f, description: e.target.value }))}
            className="w-full px-3 py-2 border border-bp-ink/20 rounded-sm bg-white text-bp-ink text-sm focus:border-bp-accent outline-none resize-none"
          />
        </div>
        <button
          type="submit"
          disabled={submitting}
          className="w-full bg-bp-accent hover:bg-bp-accentDim text-white font-medium py-2.5 rounded-sm transition-colors disabled:opacity-60"
        >
          {submitting ? 'Creating...' : 'Create project'}
        </button>
      </form>
    </Modal>
  )
}
