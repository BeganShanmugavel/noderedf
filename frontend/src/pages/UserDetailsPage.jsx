import { useMemo } from 'react'
import { useParams } from 'react-router-dom'
import AppShell from '../components/AppShell'
import { useUsers } from '../hooks/useUsers'

export default function UserDetailsPage() {
  const { id } = useParams()
  const { users } = useUsers()

  const user = useMemo(() => users.find((u) => String(u.id) === String(id)), [id, users])

  return (
    <AppShell>
      <section className="page">
        <h2>User Details</h2>
        {!user ? <p>User not found.</p> : (
          <div className="card neon-card">
            <p><strong>Email:</strong> {user.email}</p>
            <p><strong>Name:</strong> {user.full_name}</p>
            <p><strong>Role:</strong> {user.role}</p>
            <p><strong>Site:</strong> {user.plants?.[0]?.site_name || 'N/A'}</p>
            <p><strong>Location:</strong> {user.plants?.[0]?.location || 'N/A'}</p>
          </div>
        )}
      </section>
    </AppShell>
  )
}
