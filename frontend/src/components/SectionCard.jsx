import './SectionCard.css'

/**
 * Renders one critique field as a "margin note" card. Accepts either
 * a plain string (prose) or an array of strings (bullet list). Cards
 * with no content are skipped by the caller, not rendered empty.
 */
export default function SectionCard({ number, title, content, tone = 'default' }) {
  const isList = Array.isArray(content)
  const isEmpty = isList ? content.length === 0 : !content

  return (
    <section className={`section-card section-card--${tone}`}>
      <header className="section-card__header">
        <span className="section-card__number">{number}</span>
        <h3 className="section-card__title">{title}</h3>
      </header>
      <div className="section-card__body">
        {isEmpty && <p className="section-card__empty">Nothing flagged here.</p>}
        {!isEmpty && isList && (
          <ul className="section-card__list">
            {content.map((item, i) => (
              <li key={i}>{item}</li>
            ))}
          </ul>
        )}
        {!isEmpty && !isList && <p className="section-card__prose">{content}</p>}
      </div>
    </section>
  )
}
