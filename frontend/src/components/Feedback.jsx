export function Spinner({ label = 'Loading' }) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 py-16 text-bp-muted">
      <div className="w-8 h-8 border-2 border-bp-line border-t-bp-accent rounded-full animate-spin" />
      <span className="font-mono text-xs uppercase tracking-widest">{label}</span>
    </div>
  )
}

export function EmptyState({ title, description, action }) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 py-16 text-center border border-dashed border-bp-line rounded-sm">
      <p className="font-display font-medium text-bp-text">{title}</p>
      {description && <p className="text-sm text-bp-muted max-w-sm">{description}</p>}
      {action}
    </div>
  )
}

export function ErrorBanner({ message }) {
  if (!message) return null
  return (
    <div className="border border-bp-danger/50 bg-bp-danger/10 text-bp-danger text-sm px-3 py-2 rounded-sm mb-4 font-mono">
      {message}
    </div>
  )
}
