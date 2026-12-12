import { configureStore } from '@reduxjs/toolkit'
import { api } from '../services/api'
import authReducer from '../features/auth/authSlice'
import interviewReducer, { saveInterview } from '../features/interview/interviewSlice'

export const store = configureStore({
  reducer: {
    [api.reducerPath]: api.reducer,
    auth: authReducer,
    interview: interviewReducer,
  },
  middleware: (getDefault) => getDefault().concat(api.middleware),
})

let lastInterview = store.getState().interview
store.subscribe(() => {
  const next = store.getState().interview
  if (next !== lastInterview) {
    lastInterview = next
    saveInterview(next)
  }
})
