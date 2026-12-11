import { useEffect, useState } from 'react'

async function api(path, { method = 'GET', body, token } = {}) {
  const headers = { 'Content-Type': 'application/json' }
  if (token) headers.Authorization = `Bearer ${token}`
  const res = await fetch(path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })
  if (res.status === 204) return null
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(typeof data.detail === 'string' ? data.detail : 'Please check the values you entered')
  }
  return data
}

const rupees = (paise) => (paise / 100).toFixed(2)
const showDate = (s) => new Date(s + 'Z').toLocaleString()

function roleFrom(token) {
  try {
    const part = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    return JSON.parse(atob(part)).role
  } catch {
    return 'user'
  }
}

const box = 'w-full rounded border border-slate-300 px-3 py-2'
const btn = 'rounded bg-indigo-600 px-4 py-2 text-white hover:bg-indigo-700 disabled:bg-slate-300'
const card = 'rounded-lg bg-white p-4 shadow'

function AuthForm({ onLogin, setMessage }) {
  const [mode, setMode] = useState('login')
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  async function submit(e) {
    e.preventDefault()
    try {
      if (mode === 'register') {
        await api('/api/auth/register', { method: 'POST', body: form })
      }
      const data = await api('/api/auth/login', {
        method: 'POST',
        body: { email: form.email, password: form.password },
      })
      onLogin(data.access_token)
    } catch (err) {
      setMessage(err.message)
    }
  }

  return (
    <div className="mx-auto mt-10 max-w-sm">
      <h1 className="mb-4 text-2xl font-bold">{mode === 'login' ? 'Login' : 'Register'}</h1>
      <form onSubmit={submit} className="space-y-3">
        {mode === 'register' && (
          <input className={box} placeholder="Name" value={form.name} onChange={set('name')} required />
        )}
        <input className={box} type="email" placeholder="Email" value={form.email} onChange={set('email')} required />
        <input className={box} type="password" placeholder="Password (6+ characters)" value={form.password} onChange={set('password')} required />
        <button className={btn + ' w-full'}>{mode === 'login' ? 'Login' : 'Create account'}</button>
      </form>
      <button className="mt-3 text-indigo-600" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
        {mode === 'login' ? 'New here? Register' : 'Already have an account? Login'}
      </button>
    </div>
  )
}

function EventsPage({ token, setMessage }) {
  const [events, setEvents] = useState([])
  const [filters, setFilters] = useState({ name: '', category: '' })
  const [tickets, setTickets] = useState({})

  async function load() {
    try {
      const params = new URLSearchParams(Object.entries(filters).filter(([, v]) => v))
      setEvents(await api(`/api/events/search?${params}`, { token }))
    } catch (err) {
      setMessage(err.message)
    }
  }

  useEffect(() => { load() }, [])

  async function book(id) {
    try {
      await api(`/api/events/${id}/bookings`, {
        method: 'POST',
        token,
        body: { tickets: Number(tickets[id] || 1) },
      })
      setMessage('Booking confirmed!')
      load()
    } catch (err) {
      setMessage(err.message)
    }
  }

  return (
    <div>
      <h2 className="mb-3 text-xl font-bold">Upcoming events</h2>
      <div className="mb-4 flex gap-2">
        <input className={box} placeholder="Search by name" value={filters.name}
          onChange={(e) => setFilters({ ...filters, name: e.target.value })} />
        <input className={box} placeholder="Category" value={filters.category}
          onChange={(e) => setFilters({ ...filters, category: e.target.value })} />
        <button className={btn} onClick={load}>Search</button>
      </div>
      <div className="grid gap-3 md:grid-cols-2">
        {events.map((e) => (
          <div key={e.id} className={card}>
            <h3 className="font-semibold">{e.name} <span className="text-sm text-slate-500">#{e.id}</span></h3>
            <p className="text-sm">{e.venue} · {e.category}</p>
            <p className="text-sm">{showDate(e.starts_at)}</p>
            <p className="text-sm">₹{rupees(e.price_paise)} per ticket · {e.seats_available} seats left</p>
            <div className="mt-3 flex items-center gap-2">
              <input type="number" min="1" className="w-20 rounded border px-2 py-1"
                value={tickets[e.id] || 1}
                onChange={(ev) => setTickets({ ...tickets, [e.id]: ev.target.value })} />
              <button className={btn} disabled={e.seats_available === 0} onClick={() => book(e.id)}>
                {e.seats_available === 0 ? 'Sold out' : 'Book'}
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

function BookingsPage({ token, setMessage }) {
  const [bookings, setBookings] = useState([])

  async function load() {
    try {
      setBookings(await api('/api/bookings/me', { token }))
    } catch (err) {
      setMessage(err.message)
    }
  }

  useEffect(() => { load() }, [])

  async function cancel(id) {
    try {
      await api(`/api/bookings/${id}/cancel`, { method: 'POST', token })
      setMessage('Booking cancelled')
      load()
    } catch (err) {
      setMessage(err.message)
    }
  }

  return (
    <div>
      <h2 className="mb-3 text-xl font-bold">My bookings</h2>
      <div className="grid gap-3 md:grid-cols-2">
        {bookings.map((b) => (
          <div key={b.id} className={card}>
            <p className="font-semibold">Booking #{b.id} for event #{b.event_id}</p>
            <p className="text-sm">{b.tickets} ticket(s) · ₹{rupees(b.total_paise)} · {b.status}</p>
            {b.status === 'confirmed' && (
              <button className="mt-3 rounded bg-red-600 px-4 py-2 text-white" onClick={() => cancel(b.id)}>
                Cancel
              </button>
            )}
          </div>
        ))}
        {bookings.length === 0 && <p>No bookings yet.</p>}
      </div>
    </div>
  )
}

function AdminPage({ token, setMessage }) {
  const emptyEvent = { event_code: '', name: '', venue: '', category: '', starts_at: '', price: '', seats: '' }
  const [form, setForm] = useState(emptyEvent)
  const [seatForm, setSeatForm] = useState({ id: '', count: '' })
  const [deleteId, setDeleteId] = useState('')
  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value })

  async function createEvent(e) {
    e.preventDefault()
    try {
      await api('/api/events', {
        method: 'POST',
        token,
        body: {
          event_code: form.event_code,
          name: form.name,
          venue: form.venue,
          category: form.category,
          starts_at: new Date(form.starts_at).toISOString(),
          price_paise: Math.round(Number(form.price) * 100),
          seats_available: Number(form.seats),
        },
      })
      setMessage('Event created')
      setForm(emptyEvent)
    } catch (err) {
      setMessage(err.message)
    }
  }

  async function addSeats(e) {
    e.preventDefault()
    try {
      await api(`/api/events/${seatForm.id}/seats`, {
        method: 'POST',
        token,
        body: { count: Number(seatForm.count) },
      })
      setMessage('Seats added')
    } catch (err) {
      setMessage(err.message)
    }
  }

  async function deleteEvent(e) {
    e.preventDefault()
    try {
      await api(`/api/events/${deleteId}`, { method: 'DELETE', token })
      setMessage('Event deleted')
    } catch (err) {
      setMessage(err.message)
    }
  }

  return (
    <div className="grid gap-6 md:grid-cols-3">
      <form onSubmit={createEvent} className={card + ' space-y-2'}>
        <h3 className="font-semibold">Add event</h3>
        {[['event_code', 'Event code'], ['name', 'Name'], ['venue', 'Venue'], ['category', 'Category']].map(([k, label]) => (
          <input key={k} className={box} placeholder={label} value={form[k]} onChange={set(k)} required />
        ))}
        <input className={box} type="datetime-local" value={form.starts_at} onChange={set('starts_at')} required />
        <input className={box} type="number" min="0" step="0.01" placeholder="Price (₹)" value={form.price} onChange={set('price')} required />
        <input className={box} type="number" min="0" placeholder="Seats" value={form.seats} onChange={set('seats')} required />
        <button className={btn + ' w-full'}>Create event</button>
      </form>

      <form onSubmit={addSeats} className={card + ' h-fit space-y-2'}>
        <h3 className="font-semibold">Add seats</h3>
        <input className={box} type="number" placeholder="Event ID" value={seatForm.id}
          onChange={(e) => setSeatForm({ ...seatForm, id: e.target.value })} required />
        <input className={box} type="number" min="1" placeholder="Seats to add" value={seatForm.count}
          onChange={(e) => setSeatForm({ ...seatForm, count: e.target.value })} required />
        <button className={btn + ' w-full'}>Add seats</button>
      </form>

      <form onSubmit={deleteEvent} className={card + ' h-fit space-y-2'}>
        <h3 className="font-semibold">Delete event</h3>
        <input className={box} type="number" placeholder="Event ID" value={deleteId}
          onChange={(e) => setDeleteId(e.target.value)} required />
        <button className="w-full rounded bg-red-600 px-4 py-2 text-white">Delete</button>
      </form>
    </div>
  )
}

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('token'))
  const [page, setPage] = useState('events')
  const [message, setMessage] = useState('')

  function login(newToken) {
    localStorage.setItem('token', newToken)
    setToken(newToken)
    setMessage('')
  }

  function logout() {
    localStorage.removeItem('token')
    setToken(null)
    setPage('events')
  }

  if (!token) {
    return (
      <div className="min-h-screen bg-slate-100 p-4">
        <AuthForm onLogin={login} setMessage={setMessage} />
        {message && <p className="mx-auto mt-4 max-w-sm text-red-600">{message}</p>}
      </div>
    )
  }

  const role = roleFrom(token)
  const tabs = role === 'admin' ? ['events', 'bookings', 'admin'] : ['events', 'bookings']
  const labels = { events: 'Events', bookings: 'My bookings', admin: 'Admin' }

  return (
    <div className="min-h-screen bg-slate-100">
      <nav className="flex items-center gap-2 bg-white p-4 shadow">
        <span className="mr-auto text-lg font-bold">Event Booking</span>
        {tabs.map((t) => (
          <button
            key={t}
            className={`rounded px-3 py-1 ${page === t ? 'bg-indigo-600 text-white' : 'text-slate-700'}`}
            onClick={() => { setPage(t); setMessage('') }}
          >
            {labels[t]}
          </button>
        ))}
        <button className="rounded border px-3 py-1" onClick={logout}>Logout</button>
      </nav>

      <main className="mx-auto max-w-5xl p-4">
        {message && <p className="mb-4 rounded bg-amber-100 p-3">{message}</p>}
        {page === 'events' && <EventsPage token={token} setMessage={setMessage} />}
        {page === 'bookings' && <BookingsPage token={token} setMessage={setMessage} />}
        {page === 'admin' && <AdminPage token={token} setMessage={setMessage} />}
      </main>
    </div>
  )
}