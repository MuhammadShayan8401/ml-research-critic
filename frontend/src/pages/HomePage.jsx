import { useEffect, useRef, useState } from 'react'
import IdeaForm from '../components/IdeaForm'
import CritiqueResult from '../components/CritiqueResult'
import ErrorBanner from '../components/ErrorBanner'
import LoadingIndicator from '../components/LoadingIndicator'
import { critiqueIdea, checkHealth, ApiError } from '../services/api'
import './HomePage.css'

export default function HomePage() {
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState(null)
  const [result, setResult] = useState(null)
  const [backendWarning, setBackendWarning] = useState(null)
  const abortRef = useRef(null)

  useEffect(() => {
    checkHealth().then((health) => {
      if (!health.reachable) {
        setBackendWarning(
          "Can't reach the backend yet. Start the FastAPI server, then try again.",
        )
      } else if (!health.gemini_configured) {
        setBackendWarning(
          'Backend is running but GEMINI_API_KEY is not set — critiques will fail until it is configured.',
        )
      }
    })
  }, [])

  async function handleSubmit(idea) {
    setIsSubmitting(true)
    setError(null)
    setResult(null)

    if (abortRef.current) abortRef.current.abort()
    const controller = new AbortController()
    abortRef.current = controller

    try {
      const data = await critiqueIdea(idea, { signal: controller.signal })
      setResult(data)
    } catch (err) {
      if (err.name === 'AbortError') return
      if (err instanceof ApiError) {
        setError(err.message)
      } else {
        setError('Something unexpected went wrong. Please try again.')
      }
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <main className="home-page">
      <header className="home-page__hero">
        <span className="home-page__kicker">FL-07 · Research Review Agent</span>
        <h1 className="home-page__title">ML Research Critic</h1>
        <p className="home-page__subtitle">Challenge your ML idea before you build it.</p>
      </header>

      {backendWarning && <ErrorBanner message={backendWarning} onDismiss={() => setBackendWarning(null)} />}

      <IdeaForm onSubmit={handleSubmit} isSubmitting={isSubmitting} />

      {isSubmitting && <LoadingIndicator />}
      {error && !isSubmitting && <ErrorBanner message={error} onDismiss={() => setError(null)} />}

      {result && !isSubmitting && <CritiqueResult result={result} />}
    </main>
  )
}
