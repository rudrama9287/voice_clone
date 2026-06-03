import { useState, useEffect, useRef } from 'react'
import { voicesAPI } from '../services/api'
import { UploadZone } from '../components/Shared'

const LANGUAGES = ['English','Hindi','Telugu','Tamil','Kannada','Marathi','Bengali','Chinese','Japanese','Korean','Spanish','French','German','Other']

function VoiceCard({ voice, onDelete, onRename }) {
  const [editing, setEditing] = useState(false)
  const [name, setName] = useState(voice.voice_name)
  const [saving, setSaving] = useState(false)

  async function saveRename() {
    if (!name.trim()) return
    setSaving(true)
    try { await onRename(voice.id, name.trim()); setEditing(false) }
    finally { setSaving(false) }
  }

  return (
    <div className="card p-4 fade-in">
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          {editing ? (
            <div className="flex gap-2 mb-2">
              <input className="input text-sm py-1.5 px-3" value={name} onChange={e => setName(e.target.value)}
                onKeyDown={e => { if (e.key === 'Enter') saveRename(); if (e.key === 'Escape') setEditing(false) }} autoFocus />
              <button onClick={saveRename} disabled={saving} className="btn-primary text-xs py-1.5 px-3">{saving ? '…' : 'Save'}</button>
              <button onClick={() => { setName(voice.voice_name); setEditing(false) }} className="btn-ghost text-xs py-1.5 px-3">Cancel</button>
            </div>
          ) : (
            <p className="font-medium text-studio-text text-sm truncate">{voice.voice_name}</p>
          )}
          <div className="flex items-center gap-3 mt-1.5 text-xs text-studio-muted font-mono">
            <span>{voice.language}</span>
            <span>·</span>
            <span>{Math.round(voice.duration_seconds)}s</span>
            <span>·</span>
            <span>{voice.sample_rate > 0 ? `${voice.sample_rate}Hz` : 'unknown Hz'}</span>
            <span>·</span>
            <span>{(voice.file_size / 1024).toFixed(0)}KB</span>
            <span>·</span>
            <span>{new Date(voice.created_at).toLocaleDateString()}</span>
          </div>
          <p className="text-xs text-studio-muted/60 mt-0.5 truncate">{voice.original_filename}</p>
        </div>
      </div>
      <div className="flex items-center gap-2 mt-3">
        {voice.preview_url && <audio controls src={voice.preview_url} className="flex-1 h-8 max-w-xs" />}
        <button onClick={() => setEditing(true)} className="btn-ghost text-xs py-1.5 px-3 ml-auto">Rename</button>
        <button onClick={() => onDelete(voice.id)} className="btn-danger text-xs py-1.5 px-3">Delete</button>
      </div>
    </div>
  )
}

export default function VoiceLibrary() {
  const [voices, setVoices] = useState([])
  const [name, setName] = useState('')
  const [language, setLanguage] = useState('English')
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')

  async function load() {
    const { data } = await voicesAPI.list()
    setVoices(data)
  }
  useEffect(() => { load() }, [])

  async function handleUpload(e) {
    e.preventDefault()
    if (!file) { setError('Select an audio file'); return }
    if (!name.trim()) { setError('Enter a voice name'); return }
    setError(''); setUploading(true)
    try {
      const fd = new FormData()
      fd.append('voice_name', name.trim())
      fd.append('language', language)
      fd.append('file', file)
      await voicesAPI.upload(fd)
      setName(''); setFile(null)
      await load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  async function handleDelete(id) {
    if (!confirm('Delete this voice? This cannot be undone.')) return
    await voicesAPI.delete(id)
    setVoices(v => v.filter(x => x.id !== id))
  }

  async function handleRename(id, newName) {
    await voicesAPI.rename(id, newName)
    setVoices(v => v.map(x => x.id === id ? { ...x, voice_name: newName } : x))
  }

  return (
    <div className="space-y-6 fade-in">
      <div>
        <h1 className="text-2xl font-semibold text-studio-text">Voice Library</h1>
        <p className="text-sm text-studio-muted mt-1">{voices.length} voice{voices.length !== 1 ? 's' : ''} saved</p>
      </div>

      <div className="card p-5">
        <h2 className="text-sm font-semibold text-studio-text mb-4">Add new voice</h2>
        <form onSubmit={handleUpload} className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label">Voice name</label>
              <input className="input" placeholder="e.g. Rudra Voice" value={name} onChange={e => setName(e.target.value)} />
            </div>
            <div>
              <label className="label">Language</label>
              <select className="input" value={language} onChange={e => setLanguage(e.target.value)}>
                {LANGUAGES.map(l => <option key={l}>{l}</option>)}
              </select>
            </div>
          </div>
          <UploadZone label="Audio file" accept=".wav,.mp3,.ogg,.flac,.m4a" file={file} onChange={setFile}
            hint="WAV or MP3 · 5–30 seconds · clear speech, no background noise" />
          {error && <p className="text-sm text-red-400">{error}</p>}
          <button type="submit" disabled={uploading} className="btn-primary">
            {uploading ? 'Uploading…' : 'Upload voice'}
          </button>
        </form>
      </div>

      {voices.length === 0 ? (
        <div className="card p-10 text-center">
          <svg className="w-10 h-10 text-studio-muted mx-auto mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="1">
            <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 12.75V12A2.25 2.25 0 014.5 9.75h15A2.25 2.25 0 0121.75 12v.75m-8.69-6.44l-2.12-2.12a1.5 1.5 0 00-1.061-.44H4.5A2.25 2.25 0 002.25 6v12a2.25 2.25 0 002.25 2.25h15A2.25 2.25 0 0021.75 18V9a2.25 2.25 0 00-2.25-2.25h-5.379a1.5 1.5 0 01-1.06-.44z" />
          </svg>
          <p className="text-sm text-studio-muted italic">No voices yet. Upload your first sample above.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {voices.map(v => (
            <VoiceCard key={v.id} voice={v} onDelete={handleDelete} onRename={handleRename} />
          ))}
        </div>
      )}
    </div>
  )
}
