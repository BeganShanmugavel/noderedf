export default function KpiCard({ title, value, unit }) {
  return (
    <div className="card neon-card kpi-card">
      <p>{title}</p>
      <h3>
        {value} {unit || ''}
      </h3>
    </div>
  )
}
