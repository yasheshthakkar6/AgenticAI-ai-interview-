const LABELS = {
  correct: 'Correct',
  partial_correct: 'Partially correct',
  incorrect: 'Incorrect',
}

export default function VerdictBadge({ verdict }) {
  if (!verdict) return null
  return <span className={`badge badge-${verdict}`}>{LABELS[verdict] ?? verdict}</span>
}
