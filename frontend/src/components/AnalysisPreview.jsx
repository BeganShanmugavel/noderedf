export default function AnalysisPreview({ preview }) {
  return (
    <div className="card neon-card">
      <h3>Instant Analysis Preview</h3>
      <pre>{JSON.stringify(preview, null, 2)}</pre>
    </div>
  )
}
