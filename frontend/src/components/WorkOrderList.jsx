export default function WorkOrderList({ workOrders = [] }) {
  return (
    <div className="card neon-card">
      <h4>Work Orders</h4>
      {workOrders.length === 0 ? <p>No work orders logged.</p> : (
        <div className="work-list">
          {workOrders.map((o) => (
            <article key={o.id}>
              <header>
                <strong>{o.title}</strong>
                <span className="pill">{o.priority}</span>
              </header>
              <p>{o.notes}</p>
              <small>{o.status} • {o.assigned_team}</small>
            </article>
          ))}
        </div>
      )}
    </div>
  )
}
