import { useState } from 'react'

const initial = {
  email: '',
  password: 'User@123',
  full_name: '',
  site_name: '',
  location: '',
  capacity_kw: 500,
  timezone: 'UTC',
}

export default function UserCreateForm({ onSubmit }) {
  const [form, setForm] = useState(initial)

  const submit = (e) => {
    e.preventDefault()
    onSubmit(form)
    setForm(initial)
  }

  return (
    <form className="card neon-card" onSubmit={submit}>
      <h3>Register User + Plant</h3>
      {Object.keys(form).map((k) => (
        <input key={k} value={form[k]} onChange={(e) => setForm({ ...form, [k]: e.target.value })} placeholder={k} required={k !== 'timezone'} />
      ))}
      <button>Create & Seed Telemetry</button>
    </form>
  )
}
