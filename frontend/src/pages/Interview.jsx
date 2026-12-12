import { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { Link, useNavigate } from 'react-router-dom'
import { errorMessage, useSubmitAnswerMutation } from '../services/api'
import { resetInterview } from '../features/interview/interviewSlice'
import Spinner from '../components/Spinner'
import VerdictBadge from '../components/VerdictBadge'

const TOTAL_QUESTIONS = 5
const MAX_ATTEMPTS = 2

export default function Interview() {
  const { interviewId, current, topic, history } = useSelector((s) => s.interview)

  if (!interviewId || !current) {
    return (
      <div className="card narrow center">
        <h2>No active interview</h2>
        <p className="muted">Start one from the dashboard.</p>
        <Link className="btn" to="/">Go to dashboard</Link>
      </div>
    )
  }

  return current.status === 'completed' ? (
    <Summary data={current} topic={topic} history={history} />
  ) : (
    <QuestionView interviewId={interviewId} data={current} topic={topic} history={history} />
  )
}

function QuestionView({ interviewId, data, topic, history }) {
  const [answer, setAnswer] = useState('')
  const [submitAnswer, { isLoading, error }] = useSubmitAnswerMutation()
  const progress = ((data.question_number - 1) / TOTAL_QUESTIONS) * 100
  const lastEntry = history[history.length - 1]

  const onSubmit = async (e) => {
    e.preventDefault()
    try {
      await submitAnswer({ interviewId, answer: answer.trim() }).unwrap()
      setAnswer('')
    } catch {
      /* shown below */
    }
  }

  return (
    <div className="stack">
      <div className="progress-head">
        <span className="muted">Topic: <b>{topic}</b></span>
        <span className="muted">
          Question {data.question_number} / {TOTAL_QUESTIONS} · Attempt {data.attempt} / {MAX_ATTEMPTS}
        </span>
      </div>
      <div className="progress"><div style={{ width: `${progress}%` }} /></div>

      {lastEntry && data.last_feedback && (
        <div className={`card feedback feedback-${data.last_verdict}`}>
          <div className="row-inline">
            <b>Feedback on your last answer</b>
            <VerdictBadge verdict={data.last_verdict} />
          </div>
          <p>{data.last_feedback}</p>
        </div>
      )}

      <div className="card">
        <h2 className="question">{data.question}</h2>

        {data.hint && (
          <div className="alert alert-hint">
            <b>💡 Hint:</b> {data.hint}
          </div>
        )}

        <form onSubmit={onSubmit} className="form">
          <textarea
            rows={7}
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            placeholder="Type your answer…"
            disabled={isLoading}
            required
            onKeyDown={(e) => {
              if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) onSubmit(e)
            }}
          />
          {error && <div className="alert alert-error">{errorMessage(error)}</div>}
          <div className="row-inline">
            <button className="btn" disabled={isLoading || !answer.trim()}>
              {isLoading ? 'Evaluating…' : 'Submit answer'}
            </button>
            <span className="muted small">Ctrl + Enter to submit</span>
          </div>
          {isLoading && <Spinner label="Evaluating your answer…" />}
        </form>
      </div>

      {history.length > 0 && <History history={history} />}
    </div>
  )
}

function Summary({ data, topic, history }) {
  const dispatch = useDispatch()
  const navigate = useNavigate()
  const s = data.summary ?? {}
  const total = (s.correct ?? 0) + (s.partial_correct ?? 0) + (s.incorrect ?? 0)

  const onNew = () => {
    dispatch(resetInterview())
    navigate('/')
  }

  return (
    <div className="stack">
      <div className="card">
        <h1>Interview complete 🎉</h1>
        <p className="muted">Topic: <b>{topic}</b></p>

        <div className="stats">
          <Stat label="Correct" value={s.correct ?? 0} total={total} kind="correct" />
          <Stat label="Partially correct" value={s.partial_correct ?? 0} total={total} kind="partial_correct" />
          <Stat label="Incorrect" value={s.incorrect ?? 0} total={total} kind="incorrect" />
        </div>

        {data.last_feedback && (
          <>
            <h3>Last answer <VerdictBadge verdict={data.last_verdict} /></h3>
            <p>{data.last_feedback}</p>
          </>
        )}

        {s.overall_feedback && (
          <>
            <h3>Overall feedback</h3>
            <p>{s.overall_feedback}</p>
          </>
        )}

        {s.areas_for_improvement?.length > 0 && (
          <>
            <h3>Areas for improvement</h3>
            <ul>
              {s.areas_for_improvement.map((a, i) => <li key={i}>{a}</li>)}
            </ul>
          </>
        )}

        <button className="btn" onClick={onNew}>Start a new interview</button>
      </div>

      {history.length > 0 && <History history={history} />}
    </div>
  )
}

function Stat({ label, value, total, kind }) {
  return (
    <div className={`stat stat-${kind}`}>
      <div className="stat-value">{value}<span className="muted small"> / {total}</span></div>
      <div className="muted small">{label}</div>
    </div>
  )
}

function History({ history }) {
  return (
    <details className="card">
      <summary><b>Your answers ({history.length})</b></summary>
      <ol className="history">
        {history.map((h, i) => (
          <li key={i}>
            <div className="row-inline">
              <span className="muted small">Q{h.question_number} · attempt {h.attempt}</span>
              <VerdictBadge verdict={h.verdict} />
            </div>
            <p className="history-q">{h.question}</p>
            <p className="history-a">{h.answer}</p>
            {h.feedback && <p className="muted small">{h.feedback}</p>}
          </li>
        ))}
      </ol>
    </details>
  )
}
