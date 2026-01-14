
import { useState, useEffect } from 'react'
import axios from 'axios'

const API_URL = 'http://localhost:8000'

function App() {
  const [leaders, setLeaders] = useState([])
  const [insights, setInsights] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const fetchData = async () => {
      try {
        setError(null)
        const [leadersRes, insightsRes] = await Promise.all([
          axios.get(`${API_URL}/leaders`),
          axios.get(`${API_URL}/insights`)
        ])

        if (Array.isArray(leadersRes.data)) {
          setLeaders(leadersRes.data)
        } else {
          console.warn("Leaders response was not an array:", leadersRes.data)
          setLeaders([])
        }

        if (Array.isArray(insightsRes.data)) {
          setInsights(insightsRes.data)
        } else {
          console.warn("Insights response was not an array:", insightsRes.data)
          setInsights([])
        }

      } catch (error) {
        console.error("Error fetching data:", error)
        setError(error.response?.data?.detail || error.message || "Failed to connect to backend")
      } finally {
        setLoading(false)
      }
    }
    fetchData()
  }, [])


  const [showAddModal, setShowAddModal] = useState(false)
  const [newLeader, setNewLeader] = useState({ name: '', role: '', company: '', linkedin_url: '', keywords: '' })

  const handleAddLeader = async (e) => {
    e.preventDefault()
    try {
      setLoading(true)
      setError(null)
      // Convert comma separated keywords to array
      const payload = {
        ...newLeader,
        keywords: newLeader.keywords.split(',').map(k => k.trim()).filter(k => k)
      }
      await axios.post(`${API_URL}/leaders`, payload)

      // Refresh data
      const [leadersRes, insightsRes] = await Promise.all([
        axios.get(`${API_URL}/leaders`),
        axios.get(`${API_URL}/insights`)
      ])

      if (Array.isArray(leadersRes.data)) setLeaders(leadersRes.data)
      if (Array.isArray(insightsRes.data)) setInsights(insightsRes.data)

      setShowAddModal(false)
      setNewLeader({ name: '', role: '', company: '', linkedin_url: '', keywords: '' })
      alert("Leader added! scraping started in background.")
    } catch (error) {
      console.error("Error adding leader:", error)
      alert("Failed to add leader: " + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
    }
  }

  if (loading && !leaders.length && !error) return (
    <div className="flex flex-col items-center justify-center min-h-screen">
      <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-accent mb-4"></div>
      <div className="text-xl text-accent">Loading Intelligence...</div>
    </div>
  )

  if (error) return (
    <div className="flex flex-col items-center justify-center min-h-screen text-center p-8">
      <div className="bg-red-500/10 border border-red-500/20 p-8 rounded-2xl max-w-lg">
        <h2 className="text-3xl font-bold mb-4 text-red-400">System Error</h2>
        <p className="text-lg text-slate-300 mb-6">{error}</p>
        <div className="bg-slate-900 p-4 rounded text-left text-sm font-mono text-slate-400 overflow-auto mb-6">
          Possible fixes: <br />
          1. Check backend configuration (.env) <br />
          2. Ensure Supabase database is reachable <br />
          3. Verify API keys are correct
        </div>
        <button
          onClick={() => window.location.reload()}
          className="bg-red-500 hover:bg-red-600 text-white px-6 py-2 rounded-lg font-semibold transition-colors"
        >
          Retry Connection
        </button>
      </div>
    </div>
  )

  return (
    <div className="container mx-auto p-8 max-w-6xl">
      <header className="mb-12 flex justify-between items-center">
        <div>
          <h1 className="text-5xl font-bold mb-2 bg-gradient-to-r from-cyan-400 to-indigo-400 bg-clip-text text-transparent">
            CISO Intelligence
          </h1>
          <p className="text-textSecondary text-lg">Real-time insights from India's Top Cybersecurity Leaders</p>
        </div>
        <button
          onClick={() => setShowAddModal(true)}
          className="bg-accent/10 hover:bg-accent/20 text-accent border border-accent/50 px-6 py-3 rounded-lg font-semibold transition-all hover:shadow-[0_0_15px_rgba(56,189,248,0.3)]"
        >
          + Add Target
        </button>
      </header>

      {/* Add Leader Modal */}
      {showAddModal && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="bg-slate-900 border border-white/10 p-8 rounded-2xl w-full max-w-md relative">
            <button onClick={() => setShowAddModal(false)} className="absolute top-4 right-4 text-slate-400 hover:text-white">✕</button>
            <h2 className="text-2xl font-bold mb-6 text-white">Track New Leader</h2>
            <form onSubmit={handleAddLeader} className="space-y-4">
              <div>
                <label className="block text-sm text-slate-400 mb-1">Name</label>
                <input
                  type="text" required
                  className="w-full bg-slate-800 border border-white/10 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-accent"
                  value={newLeader.name} onChange={e => setNewLeader({ ...newLeader, name: e.target.value })}
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm text-slate-400 mb-1">Role</label>
                  <input
                    type="text"
                    className="w-full bg-slate-800 border border-white/10 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-accent"
                    value={newLeader.role} onChange={e => setNewLeader({ ...newLeader, role: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm text-slate-400 mb-1">Company</label>
                  <input
                    type="text"
                    className="w-full bg-slate-800 border border-white/10 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-accent"
                    value={newLeader.company} onChange={e => setNewLeader({ ...newLeader, company: e.target.value })}
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm text-slate-400 mb-1">LinkedIn URL</label>
                <input
                  type="url"
                  className="w-full bg-slate-800 border border-white/10 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-accent"
                  placeholder="https://linkedin.com/in/..."
                  value={newLeader.linkedin_url} onChange={e => setNewLeader({ ...newLeader, linkedin_url: e.target.value })}
                />
              </div>
              <div>
                <label className="block text-sm text-slate-400 mb-1">Keywords (comma separated)</label>
                <input
                  type="text"
                  className="w-full bg-slate-800 border border-white/10 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-accent"
                  placeholder="cybersecurity, cloud security"
                  value={newLeader.keywords} onChange={e => setNewLeader({ ...newLeader, keywords: e.target.value })}
                />
              </div>
              <button type="submit" className="w-full bg-accent text-slate-900 font-bold py-3 rounded-lg hover:bg-cyan-400 transition-colors mt-2">
                Start Tracking
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Leaders Section */}
      <section className="mb-16">
        <div className="flex items-center gap-2 mb-6">
          <span className="text-accent text-xl">●</span>
          <h2 className="text-2xl font-semibold">Targets Tracked</h2>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-6">
          {leaders.map((leader) => (
            <div key={leader.id} className="bg-slate-800/50 backdrop-blur-md border border-white/10 rounded-xl p-6 hover:-translate-y-1 transition-all duration-300 hover:border-cyan-500/30 group">
              <div className="w-20 h-20 rounded-full mx-auto mb-4 border-2 border-accent bg-slate-900 flex items-center justify-center text-2xl overflow-hidden group-hover:shadow-[0_0_20px_rgba(56,189,248,0.3)] transition-shadow">
                {leader.name.charAt(0)}
              </div>
              <h3 className="font-semibold text-lg">{leader.name}</h3>
              <p className="text-sm text-textSecondary">{leader.role}</p>
              <p className="text-xs text-textSecondary uppercase tracking-widest mt-1 opacity-70">{leader.company}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Insights Section */}
      <section>
        <div className="flex items-center gap-2 mb-6">
          <span className="text-accent text-xl">●</span>
          <h2 className="text-2xl font-semibold">Latest Intelligence</h2>
        </div>

        <div className="space-y-6">
          {insights.map((item) => (
            <div key={item.id} className="bg-slate-800/40 backdrop-blur-lg border border-white/5 rounded-2xl p-6 hover:bg-slate-800/60 transition-colors">
              <div className="flex justify-between items-start mb-4">
                <div className="flex items-center gap-3">
                  <span className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider
                    ${item.source === 'linkedin' ? 'bg-blue-500/10 text-blue-400 border border-blue-500/20' :
                      item.source === 'youtube' ? 'bg-red-500/10 text-red-400 border border-red-500/20' :
                        'bg-slate-500/10 text-slate-400 border border-slate-500/20'}
                  `}>
                    {item.source || 'Unknown'}
                  </span>
                  <span className="text-textSecondary text-sm">
                    {item.leaders?.name} • {item.published_at ? new Date(item.published_at).toLocaleDateString() : 'Recent'}
                  </span>
                </div>
                <a href={item.url} target="_blank" rel="noopener noreferrer" className="text-slate-500 hover:text-white text-sm">Original Source ↗</a>
              </div>

              {item.quote && (
                <blockquote className="text-xl leading-relaxed text-slate-200 mb-6 border-l-4 border-accent pl-4 italic">
                  "{item.quote}"
                </blockquote>
              )}

              {!item.quote && item.full_text && (
                <p className="text-slate-300 mb-6 line-clamp-4">{item.full_text}</p>
              )}

              <div className="flex flex-wrap gap-3">
                {item.topic && (
                  <div className="px-3 py-1 bg-white/5 rounded-lg text-sm text-slate-400">
                    Topic: <span className="text-slate-200">{item.topic}</span>
                  </div>
                )}
                {item.sentiment && (
                  <div className="px-3 py-1 bg-white/5 rounded-lg text-sm text-slate-400">
                    Sentiment: <span className="text-emerald-400">{item.sentiment}</span>
                  </div>
                )}
                {item.tags && item.tags.map(tag => (
                  <span key={tag} className="px-3 py-1 bg-white/5 rounded-lg text-sm text-slate-400">#{tag}</span>
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}

export default App
