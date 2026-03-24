import { useEffect, useState } from 'react'
import { api } from '../api'

export function useDashboard() {
  const [dashboard, setDashboard] = useState(null)
  const [operations, setOperations] = useState(null)
  const [workOrders, setWorkOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const run = async () => {
      try {
        setLoading(true)
        const me = await api.me()
        const plantId = me?.plants?.[0]?.id
        if (!plantId) throw new Error('No assigned plant found for this user. Please contact admin.')
        const [dash, ops, orders] = await Promise.all([
          api.dashboard(plantId),
          api.operationsCenter(plantId),
          api.getWorkOrders(plantId),
        ])
        setDashboard(dash)
        setOperations(ops)
        setWorkOrders(orders)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }
    run()
  }, [])

  return { dashboard, operations, workOrders, loading, error }
}
