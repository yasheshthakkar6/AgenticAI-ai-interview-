import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { errorMessage, useRegisterMutation } from '../services/api'

const EMPTY = { first_name: '', last_name: '', username: '', password: '', password1: '' }

export default function Register() {
  const [form, setForm] = useState(EMPTY)
  const [localError, setLocalError] = useState('')
  const [register, { isLoading, error }] = useRegisterMutation()
  const navigate = useNavigate()

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  const onSubmit = async (e) => {
    e.preventDefault()
    setLocalError('')
    if (form.password !== form.password1) {
      setLocalError('Passwords do not match.')
      return
    }
    try {
      await register(form).unwrap()
      navigate('/login', { state: { registered: true } })
    } catch {
      /* shown below */
    }
  }

  return (
    <div className="card narrow">
      <h1>Create account</h1>
      <form onSubmit={onSubmit} className="form">
        <div className="row">
          <label>First name<input value={form.first_name} onChange={set('first_name')} required /></label>
          <label>Last name<input value={form.last_name} onChange={set('last_name')} required /></label>
        </div>
        <label>Username<input value={form.username} onChange={set('username')} minLength={3} required /></label>
        <label>Password<input type="password" value={form.password} onChange={set('password')} minLength={3} required /></label>
        <label>Confirm password<input type="password" value={form.password1} onChange={set('password1')} minLength={3} required /></label>
        {(localError || error) && <div className="alert alert-error">{localError || errorMessage(error)}</div>}
        <button className="btn" disabled={isLoading}>{isLoading ? 'Creating…' : 'Register'}</button>
      </form>
      <p className="muted small">Already registered? <Link to="/login">Login</Link></p>
    </div>
  )
}
