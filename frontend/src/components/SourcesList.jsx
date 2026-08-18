import './SourcesList.css'

export default function SourcesList({ sources }) {
  return (
    <div className="sources-list">
      <span className="sources-list__label">Retrieved from knowledge/</span>
      {(!sources || sources.length === 0) && (
        <p className="sources-list__empty">
          No local knowledge files matched this idea — the critique below relies on
          general ML research principles only.
        </p>
      )}
      {sources && sources.length > 0 && (
        <ul className="sources-list__items">
          {sources.map((s, i) => (
            <li key={i} title={s.snippet}>
              {s.filename}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
