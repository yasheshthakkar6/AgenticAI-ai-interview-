import { createSlice } from '@reduxjs/toolkit'
import { api } from '../../services/api'

// Holds the latest state returned by the interview graph, plus a local
// log of answered attempts so the user can see their history in this session.
const STORAGE_KEY = 'interview'

const emptyState = {
  interviewId: null,
  topic: '',
  current: null, // last response from /interview/start or /interview/{id}/answer
  history: [], // [{ question_number, question, attempt, answer, verdict, feedback }]
}

// The backend has no "get interview" endpoint, so keep the latest state locally
// to survive page reloads.
function load() {
  try {
    return { ...emptyState, ...JSON.parse(localStorage.getItem(STORAGE_KEY)) }
  } catch {
    return emptyState
  }
}

export function saveInterview(state) {
  if (state.interviewId) localStorage.setItem(STORAGE_KEY, JSON.stringify(state))
  else localStorage.removeItem(STORAGE_KEY)
}

const initialState = load()

const interviewSlice = createSlice({
  name: 'interview',
  initialState,
  reducers: {
    resetInterview: () => emptyState,
  },
  extraReducers: (builder) => {
    builder
      .addMatcher(api.endpoints.startInterview.matchFulfilled, (state, { payload, meta }) => {
        state.interviewId = payload.interview_id
        state.topic = meta.arg.originalArgs.topic
        state.current = payload
        state.history = []
      })
      .addMatcher(api.endpoints.submitAnswer.matchFulfilled, (state, { payload, meta }) => {
        const prev = state.current
        state.history.push({
          question_number: prev?.question_number,
          question: prev?.question,
          attempt: prev?.attempt,
          answer: meta.arg.originalArgs.answer,
          verdict: payload.last_verdict,
          feedback: payload.last_feedback,
        })
        state.current = payload
      })
  },
})

export const { resetInterview } = interviewSlice.actions
export default interviewSlice.reducer
