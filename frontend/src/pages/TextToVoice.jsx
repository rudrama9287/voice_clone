import { useState, useEffect } from 'react'
import { voicesAPI, generateAPI } from '../services/api'
import { AudioResult, UploadZone } from '../components/Shared'
import { useGenerate } from '../hooks/useGenerate'
import { Link } from 'react-router-dom'

const LANGUAGES = [
  { code: 'en', name: 'English' }, { code: 'hi', name: 'Hindi' },
  { code: 'zh', name: 'Chinese' }, { code: 'ja', name: 'Japanese' },
  { code: 'ko', name: 'Korean' }, { code: 'es', name: 'Spanish' },
  { code: 'fr', name: 'French' }, { code: 'de', name: 'German' },
  { code: 'it', name: 'Italian' }, { code: 'pt', name: 'Portuguese' },
  { code: 'ru', name: 'Russian' }, { code: 'ar', name: 'Arabic' },
]

export default function TextToVoice() {
  const [voices, setVoices] = useState([])
  const [selectedVoice, setSelectedVoice] = useState(null)
  const [text, setText] = useState('')
  const [language, setLanguage] = useState('en')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const gen = useGenerate()

  useEffect(() => {
    voicesAPI.list().then(({ data }) => {
      setVoices(data)
      if (data.length > 0) setSelectedVoice(data[0].id)
    }).catch(() => {})
  }, [])

  async function handleGenerate() {
    if (!selectedVoice) { setError('Select a target voice'); return }
    if (!text.trim()) { setError('Enter some text'); return }
    setError(''); setLoading(true)
    try {
      const { data } = await generateAPI.tts({ voice_id: selectedVoice, text, language })
      gen.startPoll(data.generation_id)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to start generation')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6 fade-in">
      <div>
        <h1 className="text-2xl font-semibold text-studio-text">Text → Voice</h1>
        <p className="text-sm text-studio-muted mt-1">Type text and generate speech in any cloned voice</p>
      </div>

      {/* Target voice picker */}
      <div className="card p-5">
        <p className="label">Target voice</p>
        {voices.length === 0 ? (
          <div className="text-center py-6">
            <p className="text-sm text-studio-muted">No voices in your library.</p>
            <Link to="/library" className="text-studio-accent2 text-sm hover:underline mt-1 inline-block">
              Go to Voice Library →
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-2 gap-2 max-h-48 overflow-y-auto pr-1">
            {voices.map(v => (
              <button
                key={v.id}
                onClick={() => setSelectedVoice(v.id)}
                className={`text-left p-3 rounded-xl border text-sm transition-all ${
                  selectedVoice === v.id
                    ? 'border-studio-accent/60 bg-studio-accent/10 text-studio-text'
                    : 'border-studio-border hover:border-studio-border/80 text-studio-muted'
                }`}
              >
                <p className="font-medium truncate">{v.voice_name}</p>
                <p className="text-xs text-studio-muted mt-0.5">{v.language} · {Math.round(v.duration_seconds)}s</p>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Text input */}
      <div className="card p-5">
        <label className="label">Text to speak</label>
        <textarea
          className="input resize-none"
          rows={5}
          placeholder="Type what you want the voice to say…"
          value={text}
          onChange={e => setText(e.target.value)}
          maxLength={1000}
        />
        <div className="flex items-center justify-between mt-2">
          <div>
            <label className="label mb-0">Language</label>
            <select className="input mt-1 w-44" value={language} onChange={e => setLanguage(e.target.value)}>
              {LANGUAGES.map(l => <option key={l.code} value={l.code}>{l.name}</option>)}
            </select>
          </div>
          <span className="text-xs font-mono text-studio-muted">{text.length}/1000</span>
        </div>
      </div>

      {error && <p className="text-sm text-red-400">{error}</p>}

      <button
        onClick={handleGenerate}
        disabled={loading || gen.status === 'processing' || !selectedVoice}
        className="btn-primary w-full justify-center py-3"
      >
        {loading || gen.status === 'processing' ? (
          <>
            <svg className="spin-slow w-4 h-4" fill="none" viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" strokeDasharray="60" strokeDashoffset="20" strokeLinecap="round"/>
            </svg>
            Generating…
          </>
        ) : 'Generate Voice'}
      </button>

      <AudioResult {...gen} onReset={gen.reset} />
    </div>
  )
}
