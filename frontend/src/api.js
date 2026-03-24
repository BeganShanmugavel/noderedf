const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:5000/api'

async function request(path, options = {}) {
  const token = localStorage.getItem('token')
  const headers = { ...(options.headers || {}) }
  if (!(options.body instanceof FormData)) headers['Content-Type'] = 'application/json'
  if (token) headers.Authorization = `Bearer ${token}`

  let res
  try {
    res = await fetch(`${API_BASE}${path}`, { ...options, headers })
  } catch {
    throw new Error('Network error: cannot connect to backend. Verify Flask server and API URL.')
  }

  const payload = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(payload.error || `Request failed (${res.status})`)
  return payload
}

export const api = {
  login: (email, password) => request('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) }),
  me: () => request('/me'),
  listUsers: () => request('/admin/users'),
  createUser: (body) => request('/admin/users', { method: 'POST', body: JSON.stringify(body) }),
  deleteUser: (userId) => request(`/admin/users/${userId}`, { method: 'DELETE' }),
  uploadCsv: (plantId, file) => {
    const fd = new FormData()
    fd.append('file', file)
    return request(`/admin/plants/${plantId}/upload-csv`, { method: 'POST', body: fd })
  },
  dashboard: (plantId) => request(`/plants/${plantId}/dashboard`),
  operationsCenter: (plantId) => request(`/plants/${plantId}/operations-center`),
  getWorkOrders: (plantId) => request(`/plants/${plantId}/work-orders`),
  createWorkOrder: (plantId, body) => request(`/admin/plants/${plantId}/work-orders`, { method: 'POST', body: JSON.stringify(body) }),
}
