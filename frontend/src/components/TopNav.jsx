import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function TopNav() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const signOut = () => {
    logout()
    navigate('/login')
  }

  return (
    <header className="topnav">
      <div className="logo-block">Industrial Solar Command</div>
      <nav>
        {user && <Link to="/dashboard">Dashboard</Link>}
        {user?.role === 'admin' && <Link to="/admin">Admin Console</Link>}
      </nav>
      <div className="topnav-right">
        {user ? <span className="pill">{user.role.toUpperCase()}</span> : null}
        {user ? <button onClick={signOut}>Logout</button> : <Link to="/login">Login</Link>}
      </div>
    </header>
  )
}
