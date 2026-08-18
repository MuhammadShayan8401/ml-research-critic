import { Client } from '@gradio/client'

const SPACE_NAME = 'mshayan8401/ml-research-critic-api'

export class ApiError extends Error {
  constructor(message, status = 0) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

/**
 * Connect to the Hugging Face Gradio Space
 * and submit an ML/AI research idea.
 */
export async function critiqueIdea(idea, { signal } = {}) {
  if (!idea || !idea.trim()) {
    throw new ApiError('Please enter an ML/AI research idea.')
  }

  try {
    // Allow cancellation before starting the request
    if (signal?.aborted) {
      throw new DOMException('Request aborted', 'AbortError')
    }

    const client = await Client.connect(SPACE_NAME)

    if (signal?.aborted) {
      throw new DOMException('Request aborted', 'AbortError')
    }

    const result = await client.predict('/critique_idea', {
      idea: idea.trim(),
    })

    if (!result || !result.data || result.data.length === 0) {
      throw new ApiError(
        'The backend returned an empty response.'
      )
    }

    const output = result.data[0]

    if (typeof output !== 'string') {
      return output
    }

    try {
      return JSON.parse(output)
    } catch {
      throw new ApiError(
        'The backend returned an invalid JSON response.'
      )
    }
  } catch (err) {
    if (err?.name === 'AbortError') {
      throw err
    }

    console.error('ML Research Critic error:', err)

    throw new ApiError(
      'Unable to reach the ML Research Critic backend. Please try again.'
    )
  }
}