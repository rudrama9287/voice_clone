import { useState, useEffect } from 'react'
import { historyAPI } from '../services/api'
import { StatusBadge, ModeBadge } from '../components/Shared'

export default function History() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    historyAPI.list().then(({ data }) => setItems(data)).finally(() => setLoading(false))
  }, [])

  async function handleDelete(id) {
    if (!confirm('Delete this generation and its audio files?')) return
    await historyAPI.delete(id)
    setItems(prev => prev.filter(x => x.id !== id))
  }

  if (loading) return (
    <div className="flex items-center justify-center py-24">
      <svg className="spin-slow w-6 h-6 text-studio-accent" fill="none" viewBox="0 0 24 24">
        <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" strokeDasharray="60" strokeDashoffset="20" strokeLinecap="round"/>
      </svg>
    </div>
  )

  return (
    <div className="space-y-6 fade-in">
      <div>
        <h1 className="text-2xl font-semibold text-studio-text">History</h1>
        <p className="text-sm text-studio-muted mt-1">{items.length} generation{items.length !== 1 ? 's' : ''} total</p>
      </div>

      {items.length === 0 ? (
        <div className="card p-12 text-center">
          <svg className="w-10 h-10 text-studio-muted mx-auto mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="1">
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v6h4.5m4.5 0a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <p className="text-sm text-studio-muted italic">No generations yet. Use Text → Voice or Voice → Voice.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {items.map(item => (
            <div key={item.id} className="card p-4 fade-in">
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap mb-2">
                    <ModeBadge mode={item.generation_type} />
                    <StatusBadge status={item.status} />
                    {item.voice_name && (
                      <span className="text-xs text-studio-muted font-mono bg-studio-border/50 px-2 py-0.5 rounded-full">{item.voice_name}</span>
                    )}
                    {item.duration_seconds && (
                      <span className="text-xs text-studio-muted font-mono">{item.duration_seconds.toFixed(1)}s</span>
                    )}
                    <span className="text-xs text-studio-muted ml-auto">
                      {new Date(item.created_at).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })}
                    </span>
                  </div>

                  <p className="text-sm text-studio-text line-clamp-2 mb-2">{item.text_input}</p>

                  {item.wav_url && (
                    <div className="flex items-center gap-3 mt-2 flex-wrap">
                      <audio controls src={item.wav_url} className="flex-1 max-w-sm" />
                      <div className="flex gap-2">
                        <a href={item.wav_url} download className="btn-ghost text-xs py-1.5 px-3">↓ WAV</a>
                        {item.mp3_url && <a href={item.mp3_url} download className="btn-ghost text-xs py-1.5 px-3">↓ MP3</a>}
                      </div>
                    </div>
                  )}

                  {item.status === 'failed' && item.error_message && (
                    <p className="text-xs text-red-400 mt-1">{item.error_message}</p>
                  )}
                </div>
                <button onClick={() => handleDelete(item.id)} className="btn-danger text-xs py-1.5 px-3 shrink-0">Delete</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
