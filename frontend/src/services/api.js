import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react'
import { Mutex } from './mutex'
import { setCredentials, logout } from '../features/auth/authSlice'

export const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'

const rawBaseQuery = fetchBaseQuery({
  baseUrl: API_URL,
  prepareHeaders: (headers, { getState }) => {
    const token = getState().auth.access
    if (token) headers.set('Authorization', `Bearer ${token}`)
    return headers
  },
})

// The backend returns 401 for wrong token type / unknown user, and 500 with
// "Authentication problem..!!" when the JWT fails to decode (e.g. expired).
function isAuthFailure(error) {
  if (!error) return false
  if (error.status === 401) return true
  return error.status === 500 && String(error.data?.detail ?? '').startsWith('Authentication problem')
}

const mutex = new Mutex()

const baseQueryWithReauth = async (args, api, extraOptions) => {
  await mutex.waitForUnlock()
  let result = await rawBaseQuery(args, api, extraOptions)

  const url = typeof args === 'string' ? args : args.url
  const isAuthRoute = ['/login', '/register', '/refresh'].includes(url)

  if (!isAuthRoute && isAuthFailure(result.error)) {
    const refreshToken = api.getState().auth.refresh
    if (!refreshToken) {
      api.dispatch(logout())
      return result
    }
    if (!mutex.isLocked()) {
      const release = await mutex.acquire()
      try {
        const refreshResult = await rawBaseQuery(
          { url: '/refresh', method: 'POST', body: { refresh_token: refreshToken } },
          api,
          extraOptions
        )
        if (refreshResult.data?.access) {
          api.dispatch(setCredentials(refreshResult.data))
          result = await rawBaseQuery(args, api, extraOptions)
        } else {
          api.dispatch(logout())
        }
      } finally {
        release()
      }
    } else {
      await mutex.waitForUnlock()
      result = await rawBaseQuery(args, api, extraOptions)
    }
  }
  return result
}

export const api = createApi({
  reducerPath: 'api',
  baseQuery: baseQueryWithReauth,
  tagTypes: ['Users'],
  endpoints: (build) => ({
    register: build.mutation({
      query: (body) => ({ url: '/register', method: 'POST', body }),
    }),
    login: build.mutation({
      query: (body) => ({ url: '/login', method: 'POST', body }),
    }),
    getUsers: build.query({
      query: () => '/users',
      providesTags: ['Users'],
    }),
    startInterview: build.mutation({
      query: ({ topic }) => ({ url: '/interview/start', method: 'POST', body: { topic } }),
    }),
    submitAnswer: build.mutation({
      query: ({ interviewId, answer }) => ({
        url: `/interview/${interviewId}/answer`,
        method: 'POST',
        body: { answer },
      }),
    }),
  }),
})

export const {
  useRegisterMutation,
  useLoginMutation,
  useGetUsersQuery,
  useStartInterviewMutation,
  useSubmitAnswerMutation,
} = api

// Turns RTK Query errors (incl. FastAPI 422 validation arrays) into readable text.
export function errorMessage(error) {
  if (!error) return ''
  if (error.status === 'FETCH_ERROR') return `Cannot reach the server at ${API_URL}. Is the backend running?`
  const detail = error.data?.detail
  if (Array.isArray(detail)) {
    return detail.map((d) => `${d.loc?.slice(1).join('.') || 'field'}: ${d.msg}`).join(' • ')
  }
  if (typeof detail === 'string') return detail
  return `Request failed (${error.status})`
}
