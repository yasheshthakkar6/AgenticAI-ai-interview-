import { errorMessage, useGetUsersQuery } from '../services/api'
import Spinner from '../components/Spinner'

// GET /users is admin-only on the backend; non-admins see the 403 message.
export default function Users() {
  const { data, isLoading, error, refetch, isFetching } = useGetUsersQuery()

  if (isLoading) return <Spinner label="Loading users…" />

  if (error) {
    return (
      <div className="card narrow center">
        <h2>Users</h2>
        <div className="alert alert-error">{errorMessage(error)}</div>
      </div>
    )
  }

  return (
    <div className="card">
      <div className="row-inline space-between">
        <h1>Users ({data.length})</h1>
        <button className="btn btn-ghost" onClick={refetch} disabled={isFetching}>Refresh</button>
      </div>
      <table className="table">
        <thead>
          <tr><th>ID</th><th>Username</th><th>Name</th><th>Admin</th><th>Created</th></tr>
        </thead>
        <tbody>
          {data.map((u) => (
            <tr key={u.id}>
              <td>{u.id}</td>
              <td>{u.username}</td>
              <td>{u.first_name} {u.last_name}</td>
              <td>{u.is_admin ? 'Yes' : 'No'}</td>
              <td>{u.created_at ? new Date(u.created_at).toLocaleString() : '—'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
