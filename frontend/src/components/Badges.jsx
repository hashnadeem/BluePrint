const STATUS_STYLES = {
  todo: 'border-bp-muted text-bp-muted',
  in_progress: 'border-bp-warn text-bp-warn',
  done: 'border-bp-success text-bp-success',
}

const STATUS_LABELS = {
  todo: 'To Do',
  in_progress: 'In Progress',
  done: 'Done',
}

const PRIORITY_STYLES = {
  low: 'border-bp-muted text-bp-muted',
  medium: 'border-bp-warn text-bp-warn',
  high: 'border-bp-accent text-bp-accent',
}

export function StatusBadge({ status }) {
  return (
    <span className={`bp-stamp ${STATUS_STYLES[status] || STATUS_STYLES.todo} bg-bp-ink/5`}>
      {STATUS_LABELS[status] || status}
    </span>
  )
}

export function PriorityStamp({ priority }) {
  return (
    <span className={`bp-stamp ${PRIORITY_STYLES[priority] || PRIORITY_STYLES.medium} bg-bp-ink/5`}>
      {priority}
    </span>
  )
}
