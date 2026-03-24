export default function AlertList({ alerts = [] }) {
  return (
    <div className="card neon-card">
      <h4>Active Alerts</h4>
      {alerts.length === 0 ? <p>No active alerts.</p> : (
        <ul className="alert-list">
          {alerts.map((alert, idx) => (
            <li key={`${alert.category}-${idx}`}>
              <span className={`alert-chip ${alert.severity}`}>{alert.severity}</span>
              <span>{alert.message}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
