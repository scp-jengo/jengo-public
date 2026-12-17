import { useEffect, useState } from 'react'

interface Me {
  userId: number
  name: string
  email: string
  iamRoles: string[]
}

async function fetchMe(): Promise<Me | null> {
  try {
    const res = await fetch('/api/auth/me', { credentials: 'same-origin' })
    if (!res.ok) return null
    return await res.json()
  } catch {
    return null
  }
}

export default function App() {
  const [me, setMe] = useState<Me | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchMe().then(u => { setMe(u); setLoading(false) })
  }, [])

  if (loading) return <div style={{ padding: '2rem' }}>Loading…</div>

  if (!me) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: '100vh' }}>
        <div style={{ textAlign: 'center' }}>
          <h1>JengoStarter</h1>
          <p>Please sign in to continue.</p>
          <a href="/api/auth/login" style={{
            background: '#2563eb', color: '#fff', padding: '.6rem 1.2rem',
            borderRadius: '6px', textDecoration: 'none', fontWeight: 600,
          }}>
            Log in
          </a>
        </div>
      </div>
    )
  }

  return (
    <div style={{ padding: '2rem', fontFamily: 'system-ui, sans-serif' }}>
      <h1>JengoStarter</h1>
      <p>Signed in as <strong>{me.name}</strong> ({me.email})</p>
      <p style={{ color: '#64748b', fontSize: '14px' }}>
        Roles: {me.iamRoles.length ? me.iamRoles.join(', ') : 'none'}
      </p>
      <hr style={{ margin: '1rem 0', borderColor: '#e2e8f0' }} />
      <p style={{ color: '#64748b' }}>
        Replace this with your app. The backend is at <code>/api/</code>.
      </p>
    </div>
  )
}
