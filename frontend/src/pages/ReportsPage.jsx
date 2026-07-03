import { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { FileBarChart, Clock, AlertTriangle } from 'lucide-react'
import { projectsApi } from '../api/endpoints'
import { Spinner, ErrorBanner, EmptyState } from '../components/Feedback'

const STATUS_COLORS = { todo: '#8FAFC4', in_progress: '#F4C430', done: '#2ECC71' }
const PRIORITY_COLORS = { low: '#8FAFC4', medium: '#F4C430', high: '#FF6B35' }

export default function ReportsPage() {
  const [projects, setProjects] = useState([])
  const [selectedId, setSelectedId] = useState('')
  const [report, setReport] = useState(null)
  const [loadingProjects, setLoadingProjects] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => {
    projectsApi.list({ page_size: 100 }).then((res) => {
      setProjects(res.data.data)
      if (res.data.data.length > 0) setSelectedId(String(res.data.data[0].id))
    }).finally(() => setLoadingProjects(false))
  }, [])

  const generate = async () => {
    if (!selectedId) return
    setGenerating(true)
    setError(null)
    setReport(null)
    try {
      const res = await projectsApi.report(selectedId)
      setReport(res.data.data)
    } catch (err) {
      setError(err.message)
    } finally {
      setGenerating(false)
    }
  }

  const statusData = report ? Object.entries(report.tasks_by_status).map(([k, v]) => ({ name: k, value: v, fill: STATUS_COLORS[k] })) : []
  const priorityData = report ? Object.entries(report.tasks_by_priority).map(([k, v]) => ({ name: k, value: v, fill: PRIORITY_COLORS[k] })) : []

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 py-8">
      <h1 className="font-display font-semibold text-2xl text-bp-text mb-1">Reports</h1>
      <p className="text-bp-muted text-sm mb-6">
        Synchronous aggregation — the request blocks server-side until the full report is computed.
      </p>

      {loadingProjects ? (
        <Spinner label="Loading projects" />
      ) : projects.length === 0 ? (
        <EmptyState title="No projects to report on" description="Create a project first." />
      ) : (
        <>
          <div className="flex flex-wrap items-center gap-3 mb-6">
            <select
              value={selectedId}
              onChange={(e) => setSelectedId(e.target.value)}
              className="px-3 py-2 bg-bp-panel border border-bp-line rounded-sm text-sm text-bp-text focus:border-bp-accent outline-none"
            >
              {projects.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
            <button
              onClick={generate}
              disabled={generating}
              className="flex items-center gap-2 bg-bp-accent hover:bg-bp-accentDim text-white text-sm font-medium px-4 py-2 rounded-sm transition-colors disabled:opacity-60"
            >
              <FileBarChart size={16} />
              {generating ? 'Generating...' : 'Generate report'}
            </button>
          </div>

          <ErrorBanner message={error} />

          {generating && <Spinner label="Aggregating tasks and comments" />}

          {report && !generating && (
            <div className="bp-fade-in space-y-6">
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <StatCard label="Total tasks" value={report.total_tasks} />
                <StatCard label="Comments" value={report.total_comments} />
                <StatCard label="Overdue" value={report.overdue_tasks} icon={report.overdue_tasks > 0 ? <AlertTriangle size={14} className="text-bp-danger" /> : null} />
                <StatCard label="Gen. time" value={`${report.generation_time_seconds}s`} icon={<Clock size={14} className="text-bp-muted" />} />
              </div>

              <div className="grid sm:grid-cols-2 gap-4">
                <ChartCard title="Tasks by status" data={statusData} />
                <ChartCard title="Tasks by priority" data={priorityData} />
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}

function StatCard({ label, value, icon }) {
  return (
    <div className="bp-card p-4">
      <div className="flex items-center gap-1.5 text-[10px] font-mono uppercase tracking-wide text-bp-ink/50 mb-1">
        {icon} {label}
      </div>
      <div className="font-display font-semibold text-2xl text-bp-ink">{value}</div>
    </div>
  )
}

function ChartCard({ title, data }) {
  return (
    <div className="bp-card p-4">
      <h3 className="font-mono text-xs uppercase tracking-wide text-bp-ink/50 mb-3">{title}</h3>
      <ResponsiveContainer width="100%" height={180}>
        <BarChart data={data}>
          <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#10202E99' }} axisLine={false} tickLine={false} />
          <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#10202E99' }} axisLine={false} tickLine={false} width={24} />
          <Tooltip
            contentStyle={{ background: '#0F2A43', border: '1px solid #3E6E90', borderRadius: 4, fontSize: 12 }}
            labelStyle={{ color: '#E7EEF3' }}
          />
          <Bar dataKey="value" radius={[3, 3, 0, 0]}>
            {data.map((entry, i) => <Cell key={i} fill={entry.fill} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}
