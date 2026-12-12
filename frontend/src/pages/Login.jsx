import { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { errorMessage, useLoginMutation } from '../services/api'
import { selectIsAuthenticated, setCredentials } from '../features/auth/authSlice'

export default function Login() {
  const [form, setForm] = useState({ username: '', password: '' })
  const [login, { isLoading, error }] = useLoginMutation()
  const dispatch = useDispatch()
  const navigate = useNavigate()
  const location = useLocation()
  const isAuth = useSelector(selectIsAuthenticated)
  const justRegistered = location.state?.registered

  if (isAuth) return <Navigate to="/" replace />

  const onSubmit = async (e) => {
    e.preventDefault()
    try {
      const data = await login(form).unwrap()
      dispatch(setCredentials(data))
      navigate(location.state?.from?.pathname ?? '/', { replace: true })
    } catch {
      /* shown below via `error` */
    }
  }

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  return (
    <div className="card narrow">
      <h1>Welcome back</h1>
      <p className="muted">Log in to start a mock interview.</p>
      {justRegistered && <div className="alert alert-success">Account created. Please log in.</div>}
      <form onSubmit={onSubmit} className="form">
        <label>Username<input value={form.username} onChange={set('username')} required autoFocus /></label>
        <label>Password<input type="password" value={form.password} onChange={set('password')} required /></label>
        {error && <div className="alert alert-error">{errorMessage(error)}</div>}
        <button className="btn" disabled={isLoading}>{isLoading ? 'Logging in…' : 'Login'}</button>
      </form>
      <p className="muted small">No account? <Link to="/register">Register</Link></p>
    </div>
  )
}
