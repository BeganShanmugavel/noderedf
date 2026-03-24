import AppShell from '../components/AppShell'
import ErrorBanner from '../components/ErrorBanner'
import LoadingState from '../components/LoadingState'
import KpiCard from '../components/KpiCard'
import StatusCard from '../components/StatusCard'
import AlertList from '../components/AlertList'
import OperationsPanel from '../components/OperationsPanel'
import WorkOrderList from '../components/WorkOrderList'
import { useDashboard } from '../hooks/useDashboard'

export default function DashboardPage() {
  const { dashboard, operations, workOrders, loading, error } = useDashboard()

  if (loading) return <LoadingState label="Loading industrial dashboard..." />

  return (
    <AppShell>
      <section className="page">
        <h2>{dashboard?.plant_profile?.site_name || 'Solar Dashboard'}</h2>
        <ErrorBanner message={error} />

        {dashboard && (
          <>
            <div className="kpi-grid">
              <KpiCard title="Power" value={dashboard.latest_telemetry.power} unit="kW" />
              <KpiCard title="Irradiance" value={dashboard.latest_telemetry.irradiance} unit="W/m²" />
              <KpiCard title="Temperature" value={dashboard.latest_telemetry.temperature} unit="°C" />
              <KpiCard title="Efficiency" value={dashboard.latest_telemetry.efficiency} unit="%" />
            </div>

            <div className="status-grid">
              <StatusCard title="Prediction" value={`${dashboard.prediction.predicted_power} kW`} hint={`Efficiency score ${dashboard.prediction.efficiency_score}%`} />
              <StatusCard title="Fault Risk" value={dashboard.fault.level} hint={dashboard.anomaly.reason} />
              <StatusCard title="Weather Insight" value={dashboard.weather.source} hint={dashboard.weather_analysis} />
            </div>

            <div className="status-grid">
              <AlertList alerts={dashboard.alerts} />
              <OperationsPanel operations={operations} />
              <WorkOrderList workOrders={workOrders} />
            </div>
          </>
        )}
      </section>
    </AppShell>
  )
}
