import { Link } from 'react-router-dom'

export default function UserTable({ users, onDelete, onCsv, onWorkOrder }) {
  return (
    <div className="card neon-card">
      <h3>User Directory</h3>
      <table>
        <thead>
          <tr><th>Email</th><th>Role</th><th>Site</th><th>Actions</th></tr>
        </thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id}>
              <td>{u.email}</td>
              <td>{u.role}</td>
              <td>{u.plants?.[0]?.site_name || '-'}</td>
              <td className="actions">
                <Link to={`/admin/users/${u.id}`}>Details</Link>
                {u.role !== 'admin' && <button onClick={() => onDelete(u.id)}>Delete</button>}
                {u.plants?.[0] && (
                  <>
                    <input type="file" accept=".csv" onChange={(e) => onCsv(u.plants[0].id, e.target.files?.[0])} />
                    <button onClick={() => onWorkOrder(u.plants[0].id)}>Create Work Order</button>
                  </>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
