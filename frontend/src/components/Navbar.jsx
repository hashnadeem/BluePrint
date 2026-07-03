import { NavLink, useNavigate } from 'react-router-dom'
import { LayoutGrid, BarChart3, ShieldCheck, LogOut, DraftingCompass } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import BackendSwitcher from './BackendSwitcher'

const linkBase = 'flex items-center gap-2 px-3 py-2 text-sm font-medium rounded-sm transition-colors'
const linkActive = 'bg-bp-accent/15 text-bp-accent'
const linkInactive = 'text-bp-muted hover:text-bp-text hover:bg-bp-panel'

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <header className="border-b border-bp-line bg-bp-panel/60 backdrop-blur sticky top-0 z-30">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <div className="flex items-center gap-2 font-display font-semibold text-lg tracking-tight">
          <DraftingCompass size={20} className="text-bp-accent" />
          Blueprint
        </div>

        <nav className="hidden sm:flex items-center gap-1">
          <NavLink to="/" end className={({ isActive }) => `${linkBase} ${isActive ? linkActive : linkInactive}`}>
            <LayoutGrid size={16} /> Projects
          </NavLink>
          <NavLink to="/reports" className={({ isActive }) => `${linkBase} ${isActive ? linkActive : linkInactive}`}>
            <BarChart3 size={16} /> Reports
          </NavLink>
          {user?.role === 'admin' && (
            <NavLink to="/admin" className={({ isActive }) => `${linkBase} ${isActive ? linkActive : linkInactive}`}>
              <ShieldCheck size={16} /> Admin
            </NavLink>
          )}
        </nav>

        <div className="flex items-center gap-3">
          <BackendSwitcher />
          <div className="hidden sm:flex items-center gap-2 pl-3 border-l border-bp-line">
            <div className="w-7 h-7 rounded-full bg-bp-accent/20 text-bp-accent flex items-center justify-center font-mono text-xs font-semibold">
              {user?.name?.[0]?.toUpperCase()}
            </div>
            <div className="text-xs">
              <div className="font-medium text-bp-text leading-none">{user?.name}</div>
              <div className="text-bp-muted font-mono uppercase text-[10px] mt-0.5">{user?.role}</div>
            </div>
          </div>
          <button
            onClick={() => { logout(); navigate('/login') }}
            aria-label="Log out"
            className="text-bp-muted hover:text-bp-danger transition-colors p-2"
          >
            <LogOut size={17} />
          </button>
        </div>
      </div>

      {/* Mobile nav */}
      <nav className="sm:hidden flex items-center gap-1 px-4 pb-2 overflow-x-auto">
        <NavLink to="/" end className={({ isActive }) => `${linkBase} ${isActive ? linkActive : linkInactive} whitespace-nowrap`}>
          <LayoutGrid size={16} /> Projects
        </NavLink>
        <NavLink to="/reports" className={({ isActive }) => `${linkBase} ${isActive ? linkActive : linkInactive} whitespace-nowrap`}>
          <BarChart3 size={16} /> Reports
        </NavLink>
        {user?.role === 'admin' && (
          <NavLink to="/admin" className={({ isActive }) => `${linkBase} ${isActive ? linkActive : linkInactive} whitespace-nowrap`}>
            <ShieldCheck size={16} /> Admin
          </NavLink>
        )}
      </nav>
    </header>
  )
}
