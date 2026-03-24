export default function OperationsPanel({ operations }) {
  if (!operations?.insights) return null

  const i = operations.insights
  return (
    <div className="card neon-card">
      <h4>Operations Command Center</h4>
      <div className="mini-grid">
        <div><span>Grid Stability</span><strong>{i.grid_stability_index}%</strong></div>
        <div><span>Inverter Health</span><strong>{i.inverter_health_index}%</strong></div>
        <div><span>Thermal Risk</span><strong>{i.thermal_risk}</strong></div>
        <div><span>AI Confidence</span><strong>{i.confidence}%</strong></div>
      </div>
      <p>{i.recommendation}</p>
    </div>
  )
}
