import { useState } from 'react'
import AppShell from '../components/AppShell'
import ErrorBanner from '../components/ErrorBanner'
import UserCreateForm from '../components/UserCreateForm'
import AnalysisPreview from '../components/AnalysisPreview'
import UserTable from '../components/UserTable'
import { useUsers } from '../hooks/useUsers'
import { api } from '../api'

export default function AdminPage() {
  const { users, error, loadUsers } = useUsers()
  const [preview, setPreview] = useState(null)
  const [actionError, setActionError] = useState('')

  const createUser = async (payload) => {
    try {
      setActionError('')
      const result = await api.createUser(payload)
      setPreview(result)
      await loadUsers()
    } catch (err) {
      setActionError(err.message)
    }
  }

  const deleteUser = async (userId) => {
    if (!window.confirm('Delete this non-admin user and all associated data?')) return
    try {
      setActionError('')
      const res = await api.deleteUser(userId)
      setPreview(res)
      await loadUsers()
    } catch (err) {
      setActionError(err.message)
    }
  }

  const uploadCsv = async (plantId, file) => {
    if (!file) return
    try {
      setActionError('')
      const res = await api.uploadCsv(plantId, file)
      setPreview(res)
    } catch (err) {
      setActionError(err.message)
    }
  }

  const createWorkOrder = async (plantId) => {
    try {
      const result = await api.createWorkOrder(plantId, {
        title: 'Thermal mitigation sweep',
        priority: 'high',
        notes: 'Generated from admin console for proactive industrial maintenance.',
      })
      setPreview(result)
    } catch (err) {
      setActionError(err.message)
    }
  }

  return (
    <AppShell>
      <section className="page">
        <h2>Admin Console</h2>
        <ErrorBanner message={error || actionError} />
        <div className="status-grid">
          <UserCreateForm onSubmit={createUser} />
          <AnalysisPreview preview={preview} />
        </div>
        <UserTable users={users} onDelete={deleteUser} onCsv={uploadCsv} onWorkOrder={createWorkOrder} />
      </section>
    </AppShell>
  )
}
