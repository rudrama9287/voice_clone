import { useState, useEffect } from 'react'
import { voicesAPI, generateAPI } from '../services/api'
import { AudioResult, UploadZone } from '../components/Shared'
import { useGenerate } from '../hooks/useGenerate'
import { Link } from 'react-router-dom'

export default function VoiceToVoice() {
  const [voices, setVoices] = useState([])
  const [targetVoiceId, setTargetVoiceId] = useState(null)
  const [sourceFile, setSourceFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const gen = useGenerate()

  useEffect(() => {
    voicesAPI.list().then(({ data }) => {
      setVoices(data)
      if (data.length > 0) setTargetVoiceId(data[0].id)
    }).catch(() => {})
  }, [])

  async function handleConvert() {
    if (!sourceFile) { setError('Upload your source audio'); return }
    if (!targetVoiceId) { setError('Select a target voice'); return }
    setError(''); setLoading(true)
    try {
      const fd = new FormData()
      fd.append('target_voice_id', targetVoiceId)
      fd.append('source_audio', sourceFile)
      const { data } = await generateAPI.conversion(fd)
      gen.startPoll(data.generation_id)
    } catch (err) {
      setError(err.response?.data?.detail || 'Conversion failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6 fade-in">
      <div>
        <h1 className="text-2xl font-semibold text-studio-text">Voice → Voice</h1>
        <p className="text-sm text-studio-muted mt-1">
          Upload any voice recording and convert it to sound like your target voice
        </p>
      </div>

      {/* How it works */}
      <div className="card p-4">
        <div className="flex items-center gap-3 text-sm text-studio-muted">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-full bg-studio-border flex items-center justify-center text-xs font-mono">1</div>
            <span>Source audio</span>
          </div>
          <span className="text-studio-accent">+</span>
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-full bg-studio-border flex items-center justify-center text-xs font-mono">2</div>
            <span>Target voice</span>
          </div>
          <span className="text-studio-accent">→</span>
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded-full bg-studio-accent/20 border border-studio-accent/30 flex items-center justify-center text-xs font-mono text-studio-accent">✓</div>
            <span className="text-studio-text">Converted output</span>
          </div>
        </div>
      </div>

      {/* Source audio upload */}
      <div className="card p-5">
        <UploadZone
          label="Source audio (any speaker)"
          accept=".wav,.mp3,.ogg,.flac"
          file={sourceFile}
          onChange={setSourceFile}
          hint="Upload a recording — Obama.wav, your mic recording, any voice"
        />
      </div>

      {/* Target voice */}
      <div className="card p-5">
        <p className="label">Target voice (from your library)</p>
        {voices.length === 0 ? (
          <div className="text-center py-6">
            <p className="text-sm text-studio-muted">No voices saved yet.</p>
            <Link to="/library" className="text-studio-accent2 text-sm hover:underline mt-1 inline-block">
              Go to Voice Library →
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-2 gap-2 max-h-48 overflow-y-auto pr-1">
            {voices.map(v => (
              <button
                key={v.id}
                onClick={() => setTargetVoiceId(v.id)}
                className={`text-left p-3 rounded-xl border text-sm transition-all ${
                  targetVoiceId === v.id
                    ? 'border-studio-accent/60 bg-studio-accent/10 text-studio-text'
                    : 'border-studio-border hover:border-studio-border/80 text-studio-muted'
                }`}
              >
                <p className="font-medium truncate">{v.voice_name}</p>
                <p className="text-xs text-studio-muted mt-0.5">{v.language} · {Math.round(v.duration_seconds)}s sample</p>
              </button>
            ))}
          </div>
        )}
      </div>

      {error && <p className="text-sm text-red-400">{error}</p>}

      <button
        onClick={handleConvert}
        disabled={loading || gen.status === 'processing' || !sourceFile || !targetVoiceId}
        className="btn-primary w-full justify-center py-3"
      >
        {loading || gen.status === 'processing' ? (
          <>
            <svg className="spin-slow w-4 h-4" fill="none" viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" strokeDasharray="60" strokeDashoffset="20" strokeLinecap="round"/>
            </svg>
            Converting…
          </>
        ) : 'Convert Voice'}
      </button>

      <AudioResult {...gen} onReset={gen.reset} />
    </div>
  )
}
