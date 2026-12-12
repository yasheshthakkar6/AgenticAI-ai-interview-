import { useDispatch, useSelector } from 'react-redux'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { logout, selectIsAuthenticated, selectUsername } from '../features/auth/authSlice'
import { resetInterview } from '../features/interview/interviewSlice'
import { api } from '../services/api'

export default function Navbar() {
  const isAuth = useSelector(selectIsAuthenticated)
  const username = useSelector(selectUsername)
  const dispatch = useDispatch()
  const navigate = useNavigate()

  const onLogout = () => {
    dispatch(logout())
    dispatch(resetInterview())
    dispatch(api.util.resetApiState())
    navigate('/login')
  }

  return (
    <header className="navbar">
      <Link to="/" className="brand">🎯 AI Mock Interview</Link>
      <nav>
        {isAuth ? (
          <>
            <NavLink to="/" end>Start</NavLink>
            <NavLink to="/interview">Interview</NavLink>
            <NavLink to="/users">Users</NavLink>
            <span className="muted">@{username}</span>
            <button className="btn btn-ghost" onClick={onLogout}>Logout</button>
          </>
        ) : (
          <>
            <NavLink to="/login">Login</NavLink>
            <NavLink to="/register">Register</NavLink>
          </>
        )}
      </nav>
    </header>
  )
}
