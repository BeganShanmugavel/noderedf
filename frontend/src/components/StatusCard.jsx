export default function StatusCard({ title, value, hint }) {
  return (
    <div className="card neon-card">
      <h4>{title}</h4>
      <strong>{value}</strong>
      <p>{hint}</p>
    </div>
  )
}
