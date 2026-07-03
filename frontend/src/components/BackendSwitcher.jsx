import { useState } from 'react'
import { ChevronDown, Server } from 'lucide-react'
import { useBackend } from '../context/BackendContext'

export default function BackendSwitcher() {
  const { backend, backends, switchBackend } = useBackend()
  const [open, setOpen] = useState(false)

  return (
    <div className="relative">
      <button
        onClick={() => setOpen((o) => !o)}
        className="flex items-center gap-2 px-3 py-1.5 border border-bp-line rounded-sm text-xs font-mono uppercase tracking-wider text-bp-muted hover:text-bp-text hover:border-bp-muted transition-colors"
      >
        <Server size={13} />
        {backends[backend].label}
        <ChevronDown size={13} />
      </button>
      {open && (
        <div className="absolute right-0 mt-2 w-40 bg-bp-panel border border-bp-line rounded-sm shadow-xl z-40 overflow-hidden">
          {Object.entries(backends).map(([key, cfg]) => (
            <button
              key={key}
              onClick={() => { setOpen(false); switchBackend(key) }}
              className={`block w-full text-left px-3 py-2 text-xs font-mono uppercase tracking-wider transition-colors ${
                key === backend ? 'text-bp-accent bg-bp-bg' : 'text-bp-muted hover:text-bp-text hover:bg-bp-bg'
              }`}
            >
              {cfg.label}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
