import { useState } from 'react'
import './IdeaForm.css'

const PLACEHOLDER =
  'I want to improve indoor image segmentation by adding depth information to an RGB segmentation model...'

export default function IdeaForm({ onSubmit, isSubmitting }) {
  const [idea, setIdea] = useState('')
  const [touched, setTouched] = useState(false)

  const trimmed = idea.trim()
  const tooShort = touched && trimmed.length > 0 && trimmed.length < 10
  const isEmpty = touched && trimmed.length === 0

  function handleSubmit(e) {
    e.preventDefault()
    setTouched(true)
    if (trimmed.length < 10) return
    onSubmit(trimmed)
  }

  return (
    <form className="idea-form" onSubmit={handleSubmit}>
      <label className="idea-form__label" htmlFor="idea">
        Research idea
      </label>
      <textarea
        id="idea"
        className="idea-form__textarea"
        placeholder={PLACEHOLDER}
        value={idea}
        onChange={(e) => setIdea(e.target.value)}
        onBlur={() => setTouched(true)}
        rows={7}
        disabled={isSubmitting}
      />
      <div className="idea-form__footer">
        <span className="idea-form__hint">
          {isEmpty && 'Enter a research idea to critique.'}
          {tooShort && 'Add a bit more detail — a sentence or two about what you\u2019d try.'}
          {!isEmpty && !tooShort && '\u00A0'}
        </span>
        <button
          type="submit"
          className="idea-form__submit"
          disabled={isSubmitting || trimmed.length < 10}
        >
          {isSubmitting ? 'Analyzing research idea…' : 'Critique My Idea'}
        </button>
      </div>
    </form>
  )
}
