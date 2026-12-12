import { createSlice } from '@reduxjs/toolkit'

const STORAGE_KEY = 'auth'

function decodeUsername(token) {
  try {
    const payload = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')))
    return payload.username ?? null
  } catch {
    return null
  }
}

function load() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) ?? {}
  } catch {
    return {}
  }
}

const saved = load()

const initialState = {
  access: saved.access ?? null,
  refresh: saved.refresh ?? null,
  username: saved.access ? decodeUsername(saved.access) : null,
}

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    // Payload is the /login or /refresh response: { access, refresh, token_type }
    setCredentials(state, { payload }) {
      state.access = payload.access
      state.refresh = payload.refresh
      state.username = decodeUsername(payload.access)
      localStorage.setItem(STORAGE_KEY, JSON.stringify({ access: payload.access, refresh: payload.refresh }))
    },
    logout(state) {
      state.access = null
      state.refresh = null
      state.username = null
      localStorage.removeItem(STORAGE_KEY)
    },
  },
})

export const { setCredentials, logout } = authSlice.actions
export const selectIsAuthenticated = (s) => Boolean(s.auth.access)
export const selectUsername = (s) => s.auth.username
export default authSlice.reducer
