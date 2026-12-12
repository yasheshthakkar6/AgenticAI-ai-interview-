import { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { useNavigate } from 'react-router-dom'
import { errorMessage, useStartInterviewMutation } from '../services/api'
import { resetInterview } from '../features/interview/interviewSlice'
import Spinner from '../components/Spinner'

const SUGGESTIONS = ['Python', 'React', 'SQL', 'System Design', 'Machine Learning', 'FastAPI']

export default function Dashboard() {
  const [topic, setTopic] = useState('')
  const [startInterview, { isLoading, error }] = useStartInterviewMutation()
  const { interviewId, current, topic: activeTopic } = useSelector((s) => s.interview)
  const dispatch = useDispatch()
  const navigate = useNavigate()
  const hasActive = interviewId && current?.status === 'in_progess'

  const onStart = async (e) => {
    e.preventDefault()
    try {
      await startInterview({ topic: topic.trim() }).unwrap()
      navigate('/interview')
    } catch {
      /* shown below */
    }
  }

  return (
    <div className="stack">
      {hasActive && (
        <div className="card highlight">
          <h3>Interview in progress</h3>
          <p className="muted">
            Topic: <b>{activeTopic}</b> · Question {current.question_number}
          </p>
          <div className="row-inline">
            <button className="btn" onClick={() => navigate('/interview')}>Resume</button>
            <button className="btn btn-ghost" onClick={() => dispatch(resetInterview())}>Discard</button>
          </div>
        </div>
      )}

      <div className="card">
        <h1>Start a mock interview</h1>
        <p className="muted">
          You'll get 5 questions on your topic. Each question allows up to 2 attempts — if you
          miss the first, you'll receive a hint.
        </p>
        <form onSubmit={onStart} className="form">
          <label>
            Topic
            <input
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="e.g. Python decorators"
              minLength={2}
              required
              disabled={isLoading}
            />
          </label>
          <div className="chips">
            {SUGGESTIONS.map((s) => (
              <button type="button" key={s} className="chip" onClick={() => setTopic(s)} disabled={isLoading}>
                {s}
              </button>
            ))}
          </div>
          {error && <div className="alert alert-error">{errorMessage(error)}</div>}
          <button className="btn" disabled={isLoading || topic.trim().length < 2}>
            {isLoading ? 'Preparing…' : 'Start interview'}
          </button>
          {isLoading && <Spinner label="Generating your first question…" />}
        </form>
      </div>
    </div>
  )
}
