import { useEffect, useState, useCallback } from 'react'
import { useParams, Link } from 'react-router-dom'
import { ArrowLeft, Plus, Search, MessageSquare, Trash2, Tag as TagIcon } from 'lucide-react'
import { projectsApi, tasksApi, commentsApi } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import { StatusBadge, PriorityStamp } from '../components/Badges'
import { Spinner, EmptyState, ErrorBanner } from '../components/Feedback'
import Modal from '../components/Modal'

const STATUS_COLUMNS = [
  { key: 'todo', label: 'To Do' },
  { key: 'in_progress', label: 'In Progress' },
  { key: 'done', label: 'Done' },
]

export default function ProjectPage() {
  const { id } = useParams()
  const { user } = useAuth()
  const [project, setProject] = useState(null)
  const [tasks, setTasks] = useState([])
  const [meta, setMeta] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [filters, setFilters] = useState({ search: '', priority: '', status: '' })
  const [page, setPage] = useState(1)
  const [showCreateTask, setShowCreateTask] = useState(false)
  const [activeTask, setActiveTask] = useState(null)

  const loadProject = useCallback(async () => {
    const res = await projectsApi.get(id)
    setProject(res.data.data)
  }, [id])

  const loadTasks = useCallback(async (pageNum = page) => {
    setLoading(true)
    setError(null)
    try {
      const res = await tasksApi.list({
        project_id: id,
        search: filters.search || undefined,
        priority: filters.priority || undefined,
        status: filters.status || undefined,
        page: pageNum,
        page_size: 30,
      })
      setTasks(res.data.data)
      setMeta(res.data.meta)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id, filters])

  useEffect(() => { loadProject() }, [loadProject])
  useEffect(() => { setPage(1); loadTasks(1) }, [filters]) // eslint-disable-line react-hooks/exhaustive-deps

  const grouped = STATUS_COLUMNS.reduce((acc, col) => {
    acc[col.key] = tasks.filter((t) => t.status === col.key)
    return acc
  }, {})

  const changePage = (p) => { setPage(p); loadTasks(p) }

  if (!project) return <Spinner label="Loading project" />

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 py-8">
      <Link to="/" className="inline-flex items-center gap-1.5 text-bp-muted hover:text-bp-text text-sm mb-4 transition-colors">
        <ArrowLeft size={15} /> All projects
      </Link>

      <div className="flex items-start justify-between gap-4 flex-wrap mb-6">
        <div>
          <h1 className="font-display font-semibold text-2xl text-bp-text">{project.name}</h1>
          {project.description && <p className="text-bp-muted text-sm mt-1 max-w-xl">{project.description}</p>}
        </div>
        <button
          onClick={() => setShowCreateTask(true)}
          className="flex items-center gap-2 bg-bp-accent hover:bg-bp-accentDim text-white text-sm font-medium px-4 py-2 rounded-sm transition-colors"
        >
          <Plus size={16} /> New task
        </button>
      </div>

      {/* Filters: search + priority + status - demonstrates filtering+searching+pagination together */}
      <div className="flex flex-wrap gap-3 mb-6">
        <div className="relative flex-1 min-w-[200px]">
          <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-bp-muted" />
          <input
            value={filters.search}
            onChange={(e) => setFilters((f) => ({ ...f, search: e.target.value }))}
            placeholder="Search tasks by title..."
            className="w-full pl-9 pr-3 py-2 bg-bp-panel border border-bp-line rounded-sm text-sm text-bp-text placeholder:text-bp-muted focus:border-bp-accent outline-none"
          />
        </div>
        <select
          value={filters.priority}
          onChange={(e) => setFilters((f) => ({ ...f, priority: e.target.value }))}
          className="px-3 py-2 bg-bp-panel border border-bp-line rounded-sm text-sm text-bp-text focus:border-bp-accent outline-none"
        >
          <option value="">All priorities</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
        <select
          value={filters.status}
          onChange={(e) => setFilters((f) => ({ ...f, status: e.target.value }))}
          className="px-3 py-2 bg-bp-panel border border-bp-line rounded-sm text-sm text-bp-text focus:border-bp-accent outline-none"
        >
          <option value="">All statuses</option>
          {STATUS_COLUMNS.map((c) => <option key={c.key} value={c.key}>{c.label}</option>)}
        </select>
      </div>

      <ErrorBanner message={error} />

      {loading ? (
        <Spinner label="Loading tasks" />
      ) : tasks.length === 0 ? (
        <EmptyState title="No tasks match" description="Try adjusting your filters, or create a new task." />
      ) : (
        <div className="grid sm:grid-cols-3 gap-4">
          {STATUS_COLUMNS.map((col) => (
            <div key={col.key}>
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-mono text-xs uppercase tracking-widest text-bp-muted">{col.label}</h3>
                <span className="font-mono text-xs text-bp-muted">{grouped[col.key].length}</span>
              </div>
              <div className="space-y-3">
                {grouped[col.key].map((t) => (
                  <button
                    key={t.id}
                    onClick={() => setActiveTask(t)}
                    className="bp-card p-4 w-full text-left hover:-translate-y-0.5 transition-transform"
                  >
                    <div className="flex items-start justify-between gap-2 mb-2">
                      <p className="font-medium text-bp-ink text-sm leading-snug">{t.title}</p>
                      <PriorityStamp priority={t.priority} />
                    </div>
                    {t.tags?.length > 0 && (
                      <div className="flex flex-wrap gap-1 mt-2">
                        {t.tags.map((tag) => (
                          <span key={tag} className="flex items-center gap-1 text-[10px] font-mono text-bp-ink/50 bg-bp-ink/5 px-1.5 py-0.5 rounded-sm">
                            <TagIcon size={9} /> {tag}
                          </span>
                        ))}
                      </div>
                    )}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {meta && meta.total_pages > 1 && (
        <div className="flex items-center justify-center gap-2 mt-8">
          {Array.from({ length: meta.total_pages }, (_, i) => i + 1).map((p) => (
            <button
              key={p}
              onClick={() => changePage(p)}
              className={`w-8 h-8 flex items-center justify-center text-xs font-mono rounded-sm transition-colors ${
                p === page ? 'bg-bp-accent text-white' : 'text-bp-muted hover:text-bp-text border border-bp-line'
              }`}
            >
              {p}
            </button>
          ))}
        </div>
      )}

      {showCreateTask && (
        <CreateTaskModal
          projectId={id}
          onClose={() => setShowCreateTask(false)}
          onCreated={() => { setShowCreateTask(false); loadTasks(1); setPage(1); loadProject() }}
        />
      )}

      {activeTask && (
        <TaskDetailModal
          task={activeTask}
          currentUser={user}
          onClose={() => setActiveTask(null)}
          onChanged={() => { loadTasks(page); setActiveTask(null) }}
        />
      )}
    </div>
  )
}

function CreateTaskModal({ projectId, onClose, onCreated }) {
  const [form, setForm] = useState({ title: '', description: '', priority: 'medium', tags: '' })
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState(null)

  const submit = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    setError(null)
    try {
      await tasksApi.create({
        title: form.title,
        description: form.description || undefined,
        project_id: Number(projectId),
        priority: form.priority,
        tags: form.tags.split(',').map((t) => t.trim()).filter(Boolean),
      })
      onCreated()
    } catch (err) {
      setError(err.errors ? Object.values(err.errors).flat().join(' ') : err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Modal title="New task" onClose={onClose}>
      <ErrorBanner message={error} />
      <form onSubmit={submit} className="space-y-3">
        <div>
          <label className="block text-xs font-mono uppercase tracking-wide text-bp-ink/60 mb-1">Title</label>
          <input
            required
            autoFocus
            value={form.title}
            onChange={(e) => setForm((f) => ({ ...f, title: e.target.value }))}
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
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-xs font-mono uppercase tracking-wide text-bp-ink/60 mb-1">Priority</label>
            <select
              value={form.priority}
              onChange={(e) => setForm((f) => ({ ...f, priority: e.target.value }))}
              className="w-full px-3 py-2 border border-bp-ink/20 rounded-sm bg-white text-bp-ink text-sm focus:border-bp-accent outline-none"
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-mono uppercase tracking-wide text-bp-ink/60 mb-1">Tags</label>
            <input
              value={form.tags}
              onChange={(e) => setForm((f) => ({ ...f, tags: e.target.value }))}
              placeholder="frontend, urgent"
              className="w-full px-3 py-2 border border-bp-ink/20 rounded-sm bg-white text-bp-ink text-sm focus:border-bp-accent outline-none"
            />
          </div>
        </div>
        <button
          type="submit"
          disabled={submitting}
          className="w-full bg-bp-accent hover:bg-bp-accentDim text-white font-medium py-2.5 rounded-sm transition-colors disabled:opacity-60"
        >
          {submitting ? 'Creating...' : 'Create task'}
        </button>
      </form>
    </Modal>
  )
}

function TaskDetailModal({ task, currentUser, onClose, onChanged }) {
  const [comments, setComments] = useState([])
  const [loadingComments, setLoadingComments] = useState(true)
  const [newComment, setNewComment] = useState('')
  const [status, setStatus] = useState(task.status)
  const [updating, setUpdating] = useState(false)

  useEffect(() => {
    commentsApi.list(task.id).then((res) => setComments(res.data.data)).finally(() => setLoadingComments(false))
  }, [task.id])

  const updateStatus = async (newStatus) => {
    setStatus(newStatus)
    setUpdating(true)
    try {
      await tasksApi.update(task.id, { status: newStatus })
      onChanged()
    } finally {
      setUpdating(false)
    }
  }

  const submitComment = async (e) => {
    e.preventDefault()
    if (!newComment.trim()) return
    const res = await commentsApi.create(task.id, { author_id: currentUser.id, body: newComment })
    setComments((c) => [...c, res.data.data])
    setNewComment('')
  }

  const deleteTask = async () => {
    if (!confirm('Delete this task? This cannot be undone.')) return
    await tasksApi.remove(task.id)
    onChanged()
  }

  return (
    <Modal title={task.title} onClose={onClose} wide>
      <div className="flex items-center gap-2 mb-4 flex-wrap">
        <StatusBadge status={status} />
        <PriorityStamp priority={task.priority} />
        {task.tags?.map((tag) => (
          <span key={tag} className="text-[10px] font-mono text-bp-ink/50 bg-bp-ink/5 px-1.5 py-0.5 rounded-sm">#{tag}</span>
        ))}
      </div>

      {task.description && <p className="text-sm text-bp-ink/70 mb-4">{task.description}</p>}

      <div className="flex items-center gap-2 mb-6">
        <span className="text-xs font-mono uppercase text-bp-ink/50 mr-1">Move to:</span>
        {STATUS_COLUMNS.map((col) => (
          <button
            key={col.key}
            disabled={updating}
            onClick={() => updateStatus(col.key)}
            className={`text-xs px-2.5 py-1 rounded-sm border transition-colors ${
              status === col.key ? 'bg-bp-ink text-bp-paper border-bp-ink' : 'text-bp-ink/60 border-bp-ink/20 hover:border-bp-ink/50'
            }`}
          >
            {col.label}
          </button>
        ))}
      </div>

      <div className="border-t border-bp-ink/10 pt-4">
        <h3 className="flex items-center gap-1.5 text-xs font-mono uppercase tracking-wide text-bp-ink/50 mb-3">
          <MessageSquare size={13} /> Comments
        </h3>
        {loadingComments ? (
          <p className="text-xs text-bp-ink/40">Loading...</p>
        ) : (
          <div className="space-y-2 max-h-48 overflow-y-auto mb-3">
            {comments.length === 0 && <p className="text-xs text-bp-ink/40">No comments yet.</p>}
            {comments.map((c) => (
              <div key={c.id} className="bg-bp-ink/5 rounded-sm px-3 py-2 text-sm text-bp-ink/80">
                {c.body}
              </div>
            ))}
          </div>
        )}
        <form onSubmit={submitComment} className="flex gap-2">
          <input
            value={newComment}
            onChange={(e) => setNewComment(e.target.value)}
            placeholder="Add a comment..."
            className="flex-1 px-3 py-2 border border-bp-ink/20 rounded-sm bg-white text-bp-ink text-sm focus:border-bp-accent outline-none"
          />
          <button type="submit" className="px-3 py-2 bg-bp-ink text-bp-paper text-xs font-mono uppercase rounded-sm hover:bg-bp-ink/80 transition-colors">
            Post
          </button>
        </form>
      </div>

      <button
        onClick={deleteTask}
        className="flex items-center gap-1.5 text-bp-danger text-xs font-mono uppercase tracking-wide mt-6 hover:underline"
      >
        <Trash2 size={13} /> Delete task
      </button>
    </Modal>
  )
}
