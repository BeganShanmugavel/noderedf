import TopNav from './TopNav'

export default function AppShell({ children }) {
  return (
    <div className="app-shell">
      <TopNav />
      <main className="content-wrap">{children}</main>
    </div>
  )
}
