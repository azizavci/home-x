import { useState, useEffect } from 'react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer,
} from 'recharts'

const API_BASE = '/api'

function formatTime(isoString) {
  const d = new Date(isoString)
  return d.toLocaleTimeString('tr-TR', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}

function ScoreBar({ score }) {
  const color = score >= 85 ? '#4caf50' : score >= 60 ? '#ff9800' : score >= 35 ? '#ff5722' : '#e53935'
  return (
    <div className="score-bar-wrap">
      <div className="score-bar-track">
        <div className="score-bar-fill" style={{ width: `${score}%`, background: color }} />
      </div>
      <span className="score-bar-value" style={{ color }}>{score}</span>
    </div>
  )
}

export default function App() {
  const [latest, setLatest] = useState(null)
  const [records, setRecords] = useState([])
  const [stats, setStats] = useState(null)
  const [online, setOnline] = useState(false)
  const [arduinoConnected, setArduinoConnected] = useState(false)
  const [error, setError] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [showScaleModal, setShowScaleModal] = useState(false)

  const ARDUINO_MODES = [
    { id: 0, mod: 'Uyku',     luxMin: 0,   luxMax: 50,   aciklama: 'Tamamen karanlık' },
    { id: 1, mod: 'Film',     luxMin: 50,  luxMax: 150,  aciklama: 'Loş, ekrana odaklan' },
    { id: 2, mod: 'Romantik', luxMin: 100, luxMax: 200,  aciklama: 'Loş, sıcak ışık' },
    { id: 3, mod: 'Sohbet',   luxMin: 150, luxMax: 350,  aciklama: 'Orta aydınlık' },
    { id: 4, mod: 'Kitap',    luxMin: 300, luxMax: 500,  aciklama: 'Net okuma ışığı' },
    { id: 5, mod: 'Mutfak',   luxMin: 350, luxMax: 550,  aciklama: 'Yemek hazırlama' },
    { id: 6, mod: 'Ofis',     luxMin: 400, luxMax: 600,  aciklama: 'Bilgisayar çalışması' },
    { id: 7, mod: 'ElIsi',    luxMin: 500, luxMax: 750,  aciklama: 'Detaylı el işi' },
    { id: 8, mod: 'Bitki',    luxMin: 600, luxMax: 1000, aciklama: 'Bitki büyümesi için' },
  ]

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
    lux: v.lux,
    score: v.score,
  }))

  return (
    <div className="container">
      <header>
        <div className="status-row">
          <div className={`status-dot ${online ? 'online' : ''}`} />
          <span className="status-text">
            {online ? 'Live · Her saniye güncelleniyor' : 'Bağlantı yok'}
          </span>
        </div>
        <div className="status-row">
          <div className={`status-dot ${arduinoConnected ? 'online' : 'offline'}`} />
          <span className="status-text">
            Arduino: {arduinoConnected ? 'bağlı' : 'bağlı değil'}
          </span>
        </div>
        <h1>Smart Home <span>Panel</span></h1>
      </header>

      {error && <div className="error-msg">{error}</div>}

      {/* Sıcaklık + Nem */}
      <div className="cards">
        <div className="card temp">
          <div className="card-label">Sıcaklık</div>
          <div className="card-value">
            {latest ? latest.temperature : '--'}
            <span className="card-unit">°C</span>
          </div>
          <div className="card-time">{latest ? formatTime(latest.timestamp) : '--'}</div>
        </div>
        <div className="card humid">
          <div className="card-label">Nem</div>
          <div className="card-value">
            {latest ? latest.humidity : '--'}
            <span className="card-unit">%</span>
          </div>
          <div className="card-time">{latest ? formatTime(latest.timestamp) : '--'}</div>
        </div>
      </div>

      {/* Işık Kartı */}
      <div className="card light-card">
        <div className="light-card-top">
          <div>
            <div className="card-label">Işık</div>
            <div className="light-value-row">
              <span className="light-raw">{latest ? latest.lux : '--'}</span>
              <span className="light-sep">lux</span>
              <span className="light-ldr">LDR: {latest ? latest.ldr : '--'}</span>
            </div>
            <div style={{ marginTop: 6, display: 'flex', gap: 6, flexWrap: 'wrap' }}>
              {latest?.zone && <span className="badge badge-zone">{latest.zone}</span>}
              {latest?.mode && <span className="badge badge-mode">{latest.mode}</span>}
            </div>
          </div>
          <div className="light-score-block">
            <div className="light-score-num">{latest ? latest.score : '--'}</div>
            <div className="light-score-label">Konfor Puanı</div>
          </div>
        </div>
        <ScoreBar score={latest ? latest.score : 0} />
        <div style={{ textAlign: 'right', marginTop: '8px' }}>
          <button className="btn-details" onClick={() => setShowScaleModal(true)}>Işık Skalası</button>
        </div>
      </div>

      {/* İstatistikler */}
      <div className="stats-bar">
        <div className="stat">
          <div className="stat-value">{stats ? stats.total_records : '--'}</div>
          <div className="stat-label">Toplam Kayıt</div>
        </div>
        <div className="stat">
          <div className="stat-value">{stats ? stats.last_50_avg_temperature + '°C' : '--'}</div>
          <div className="stat-label">Ort. Sıcaklık</div>
        </div>
        <div className="stat">
          <div className="stat-value">{stats ? stats.last_50_avg_humidity + '%' : '--'}</div>
          <div className="stat-label">Ort. Nem</div>
        </div>
        <div className="stat">
          <div className="stat-value">{stats ? stats.last_50_avg_lux + ' lx' : '--'}</div>
          <div className="stat-label">Ort. Işık</div>
        </div>
        <div className="stat">
          <div className="stat-value">{stats ? stats.last_50_avg_score : '--'}</div>
          <div className="stat-label">Ort. Puan</div>
        </div>
      </div>

      {/* Grafik */}
      <div className="chart-section">
        <div className="chart-header">
          <div className="chart-title">Son Okumalar</div>
          <div className="chart-legend">
            <div className="legend-item"><div className="legend-dot" style={{ background: '#e05c2a' }} />Sıcaklık</div>
            <div className="legend-item"><div className="legend-dot" style={{ background: '#1a8fb5' }} />Nem</div>
            <div className="legend-item"><div className="legend-dot" style={{ background: '#f5a623' }} />Lux</div>
            <div className="legend-item"><div className="legend-dot" style={{ background: '#4caf50' }} />Puan</div>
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
            <Line type="monotone" dataKey="lux" stroke="#f5a623" dot={false} strokeWidth={2} />
            <Line type="monotone" dataKey="score" stroke="#4caf50" dot={false} strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div style={{ textAlign: 'right', marginTop: '8px' }}>
        <button className="btn-details" onClick={() => setShowModal(true)}>Tablo</button>
      </div>

      {showScaleModal && (
        <div className="modal-overlay" onClick={() => setShowScaleModal(false)}>
          <div className="modal-box" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h5>Aktivite Işık Skalası</h5>
              <button className="modal-close" onClick={() => setShowScaleModal(false)}>×</button>
            </div>
            <div className="modal-body">
              {latest && (
                <div className="scale-current">
                  Şu an: <strong>{latest.lux} lux</strong>
                  <span className="badge badge-zone" style={{ marginLeft: 8 }}>{latest.zone}</span>
                  <span className="badge badge-mode" style={{ marginLeft: 6 }}>{latest.mode}</span>
                  <span style={{ marginLeft: 8, color: '#888', fontSize: 12 }}>Puan: {latest.score}</span>
                </div>
              )}
              <table>
                <thead>
                  <tr>
                    <th>Mod</th>
                    <th>Lux Aralığı</th>
                    <th>Açıklama</th>
                    <th>Arduino Komutu</th>
                  </tr>
                </thead>
                <tbody>
                  {ARDUINO_MODES.map(a => {
                    const isCurrent = latest?.mode === a.mod
                    return (
                      <tr key={a.id} className={isCurrent ? 'scale-row-active' : ''}>
                        <td>
                          <span className="badge badge-mode">{a.mod}</span>
                        </td>
                        <td style={{ color: '#777' }}>{a.luxMin} – {a.luxMax} lux</td>
                        <td style={{ color: '#777', fontSize: 12 }}>{a.aciklama}</td>
                        <td><code>MOD:{a.id}</code></td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
            <div className="modal-footer">
              <button className="btn-details" onClick={() => setShowScaleModal(false)}>Kapat</button>
            </div>
          </div>
        </div>
      )}

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal-box" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h5>Veri Tablosu</h5>
              <button className="modal-close" onClick={() => setShowModal(false)}>×</button>
            </div>
            <div className="modal-body">
              <table>
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Sıcaklık</th>
                    <th>Nem</th>
                    <th>LDR</th>
                    <th>Lux</th>
                    <th>Zon</th>
                    <th>Mod</th>
                    <th>Puan</th>
                    <th>Zaman</th>
                  </tr>
                </thead>
                <tbody>
                  {records.length === 0
                    ? <tr><td colSpan={9} style={{ textAlign: 'center', color: '#aaa', padding: '16px' }}>Henüz veri yok</td></tr>
                    : records.map(v => (
                      <tr key={v.id}>
                        <td>{v.id}</td>
                        <td className="val-temp">{v.temperature}°C</td>
                        <td className="val-humid">{v.humidity}%</td>
                        <td>{v.ldr}</td>
                        <td className="val-light">{v.lux}</td>
                        <td><span className="badge badge-zone">{v.zone}</span></td>
                        <td><span className="badge badge-mode">{v.mode}</span></td>
                        <td className="val-score">{v.score}</td>
                        <td>{formatTime(v.timestamp)}</td>
                      </tr>
                    ))
                  }
                </tbody>
              </table>
            </div>
            <div className="modal-footer">
              <button className="btn-details" onClick={() => setShowModal(false)}>Kapat</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
