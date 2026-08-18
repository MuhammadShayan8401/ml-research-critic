const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

/**
 * Send a research idea to the backend and return the structured critique.
 * Throws ApiError with a message that's safe to show directly to the user.
 */
export async function critiqueIdea(idea, { signal } = {}) {
  let response
  try {
    response = await fetch(`${API_URL}/api/critique`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ idea }),
      signal,
    })
  } catch (err) {
    if (err.name === 'AbortError') throw err
    throw new ApiError(
      "Can't reach the backend. Check that the FastAPI server is running and VITE_API_URL is correct.",
      0,
    )
  }

  let payload = null
  try {
    payload = await response.json()
  } catch {
    // response wasn't JSON at all
  }

  if (!response.ok) {
    const detail =
      (payload && (payload.detail || payload.error)) ||
      `Request failed with status ${response.status}.`
    throw new ApiError(detail, response.status)
  }

  return payload
}

/** Quick backend reachability + config check. Never throws. */
export async function checkHealth() {
  try {
    const response = await fetch(`${API_URL}/api/health`)
    if (!response.ok) return { reachable: false }
    const data = await response.json()
    return { reachable: true, ...data }
  } catch {
    return { reachable: false }
  }
}
