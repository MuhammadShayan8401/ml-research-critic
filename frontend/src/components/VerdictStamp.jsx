import './VerdictStamp.css'

const VERDICT_STYLES = {
  Strong: { color: 'var(--stamp-green)', rotate: '-4deg' },
  Promising: { color: 'var(--stamp-teal)', rotate: '-2deg' },
  'Needs More Evidence': { color: 'var(--stamp-amber)', rotate: '3deg' },
  'High Risk': { color: 'var(--stamp-red)', rotate: '-3deg' },
  'Not Well Defined': { color: 'var(--stamp-violet)', rotate: '2deg' },
}

export default function VerdictStamp({ verdict, confidence }) {
  const style = VERDICT_STYLES[verdict] || VERDICT_STYLES['Not Well Defined']

  return (
    <div className="verdict-stamp" style={{ '--stamp-color': style.color, '--stamp-rotate': style.rotate }}>
      <div className="verdict-stamp__box">
        <span className="verdict-stamp__label">Verdict</span>
        <span className="verdict-stamp__text">{verdict}</span>
      </div>
      {confidence && (
        <span className="verdict-stamp__confidence">
          Confidence: <strong>{confidence}</strong>
        </span>
      )}
    </div>
  )
}
