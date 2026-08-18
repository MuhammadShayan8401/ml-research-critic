import './LoadingIndicator.css'

export default function LoadingIndicator() {
  return (
    <div className="loading-indicator" role="status" aria-live="polite">
      <span className="loading-indicator__cursor" aria-hidden="true" />
      <span>Analyzing research idea…</span>
    </div>
  )
}
