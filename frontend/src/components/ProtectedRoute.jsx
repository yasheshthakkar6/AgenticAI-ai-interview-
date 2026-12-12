import { useSelector } from 'react-redux'
import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { selectIsAuthenticated } from '../features/auth/authSlice'

export default function ProtectedRoute() {
  const isAuth = useSelector(selectIsAuthenticated)
  const location = useLocation()
  return isAuth ? <Outlet /> : <Navigate to="/login" replace state={{ from: location }} />
}
