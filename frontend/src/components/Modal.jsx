import { useEffect } from 'react'
import { X } from 'lucide-react'

export default function Modal({ title, onClose, children, wide = false }) {
  useEffect(() => {
    const onEsc = (e) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', onEsc)
    return () => window.removeEventListener('keydown', onEsc)
  }, [onClose])

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-bp-bg/80 backdrop-blur-sm px-4 py-10"
      onClick={onClose}
    >
      <div
        className={`bp-card w-full ${wide ? 'max-w-2xl' : 'max-w-md'} p-6 bp-fade-in`}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-display font-semibold text-lg text-bp-ink">{title}</h2>
          <button
            onClick={onClose}
            aria-label="Close"
            className="text-bp-ink/50 hover:text-bp-ink transition-colors"
          >
            <X size={18} />
          </button>
        </div>
        {children}
      </div>
    </div>
  )
}
