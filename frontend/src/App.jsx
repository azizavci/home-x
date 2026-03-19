import { useState, useEffect } from 'react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer,
} from 'recharts'

const API_BASE = '/api'

function formatTime(isoString) {
  const d = new Date(isoString)
  return d.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}

export default function App() {
  const [latest, setLatest] = useState(null)
  const [records, setRecords] = useState([])
  const [stats, setStats] = useState(null)
  const [online, setOnline] = useState(false)
  const [arduinoConnected, setArduinoConnected] = useState(false)
  const [error, setError] = useState('')
  const [showModal, setShowModal] = useState(false)

  async function fetchData() {
    try {
      const [latestRes, recordsRes, statsRes, durumRes] = await Promise.all([
        fetch(`${API_BASE}/son`),
        fetch(`${API_BASE}/veriler?limit=20`),
        fetch(`${API_BASE}/istatistik`),
        fetch(`${API_BASE}/durum`),
      ])
      const latestData = await latestRes.json()
      const recordsData = await recordsRes.json()
      const statsData = await statsRes.json()
      const durumData = await durumRes.json()

      setLatest(latestData.temperature !== undefined ? latestData : null)
      setRecords(recordsData)
      setStats(statsData.message ? null : statsData)
      setArduinoConnected(durumData.arduino_connected)
      setOnline(true)
      setError('')
    } catch {
      setOnline(false)
      setError('Cannot connect to API. Is python app.py running?')
    }
  }

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 1000)
    return () => clearInterval(interval)
  }, [])

  const chartData = [...records].reverse().map(v => ({
    time: formatTime(v.timestamp),
    temperature: v.temperature,
    humidity: v.humidity,
  }))

  return (
    <div className="container">
      <header>
        <div className="status-row">
          <div className={`status-dot ${online ? 'online' : ''}`} />
          <span className="status-text">
            {online ? 'Live · Updates every second' : 'Disconnected'}
          </span>
        </div>
        <div className="status-row">
          <div className={`status-dot ${arduinoConnected ? 'online' : 'offline'}`} />
          <span className="status-text">
            Arduino: {arduinoConnected ? 'connected' : 'not connected'}
          </span>
        </div>
        <h1>Smart Home <span>Panel</span></h1>
      </header>

      {error && <div className="error-msg">{error}</div>}

      <div className="cards">
        <div className="card temp">
          <div className="card-label">Temperature</div>
          <div className="card-value">
            {latest ? latest.temperature : '--'}
            <span className="card-unit">°C</span>
          </div>
          <div className="card-time">{latest ? formatTime(latest.timestamp) : '--'}</div>
        </div>
        <div className="card humid">
          <div className="card-label">Humidity</div>
          <div className="card-value">
            {latest ? latest.humidity : '--'}
            <span className="card-unit">%</span>
          </div>
          <div className="card-time">{latest ? formatTime(latest.timestamp) : '--'}</div>
        </div>
      </div>

      <div className="stats-bar">
        <div className="stat">
          <div className="stat-value">{stats ? stats.total_records : '--'}</div>
          <div className="stat-label">Total Records</div>
        </div>
        <div className="stat">
          <div className="stat-value">{stats ? stats.last_50_avg_temperature + '°C' : '--'}</div>
          <div className="stat-label">Avg. Temperature</div>
        </div>
        <div className="stat">
          <div className="stat-value">{stats ? stats.last_50_avg_humidity + '%' : '--'}</div>
          <div className="stat-label">Avg. Humidity</div>
        </div>
      </div>

      <div className="chart-section">
        <div className="chart-header">
          <div className="chart-title">Latest Readings</div>
          <div className="chart-legend">
            <div className="legend-item">
              <div className="legend-dot" style={{ background: '#e05c2a' }} />
              Temperature
            </div>
            <div className="legend-item">
              <div className="legend-dot" style={{ background: '#1a8fb5' }} />
              Humidity
            </div>
          </div>
        </div>
        <ResponsiveContainer width="100%" height={200}>
          <LineChart data={chartData}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.08)" />
            <XAxis dataKey="time" tick={{ fontSize: 10, fill: '#888' }} />
            <YAxis tick={{ fontSize: 10, fill: '#888' }} />
            <Tooltip />
            <Line type="monotone" dataKey="temperature" stroke="#e05c2a" dot={false} strokeWidth={2} />
            <Line type="monotone" dataKey="humidity" stroke="#1a8fb5" dot={false} strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div style={{ textAlign: 'right', marginTop: '8px' }}>
        <button className="btn-details" onClick={() => setShowModal(true)}>Details</button>
      </div>

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-box" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h5>Data Table</h5>
              <button className="modal-close" onClick={() => setShowModal(false)}>×</button>
            </div>
            <div className="modal-body">
              <table>
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Temperature</th>
                    <th>Humidity</th>
                    <th>Time</th>
                  </tr>
                </thead>
                <tbody>
                  {records.length === 0
                    ? <tr><td colSpan={4} style={{ textAlign: 'center', color: '#aaa', padding: '16px' }}>No data yet</td></tr>
                    : records.map(v => (
                      <tr key={v.id}>
                        <td>{v.id}</td>
                        <td className="val-temp">{v.temperature}°C</td>
                        <td className="val-humid">{v.humidity}%</td>
                        <td>{formatTime(v.timestamp)}</td>
                      </tr>
                    ))
                  }
                </tbody>
              </table>
            </div>
            <div className="modal-footer">
              <button className="btn-details" onClick={() => setShowModal(false)}>Close</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
