import { Link } from 'react-router-dom'

export default function NotFoundPage() {
  return (
    <div className="center-screen">
      <div className="card neon-card">
        <h2>404</h2>
        <p>Page not found.</p>
        <Link to="/dashboard">Back to dashboard</Link>
      </div>
    </div>
  )
}
