import { useRef, useState } from 'react'

// ── AudioResult ───────────────────────────────────────────────────────────────
export function AudioResult({ status, wavUrl, mp3Url, error, onReset }) {
  if (!status) return null
  const isActive = status === 'queued' || status === 'processing'
  return (
    <div className="mt-4 fade-in">
      {isActive && (
        <div className="flex items-center gap-3 p-4 rounded-xl bg-studio-surface border border-studio-border">
          <svg className="spin-slow w-5 h-5 text-studio-accent" fill="none" viewBox="0 0 24 24">
            <circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="2" strokeDasharray="60" strokeDashoffset="20" strokeLinecap="round"/>
          </svg>
          <div>
            <p className="text-sm font-medium text-studio-text capitalize">{status}…</p>
            <p className="text-xs text-studio-muted mt-0.5">AI model is working. This takes 30–90 seconds.</p>
          </div>
        </div>
      )}
      {status === 'completed' && wavUrl && (
        <div className="p-4 rounded-xl bg-emerald-950/30 border border-emerald-800/30">
          <div className="flex items-center gap-2 mb-3">
            <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            <span className="text-sm font-medium text-emerald-400">Generated successfully</span>
          </div>
          <audio controls src={wavUrl} className="mb-3 w-full" />
          <div className="flex items-center gap-2 flex-wrap">
            <a href={wavUrl} download className="btn-ghost text-xs py-1.5">↓ Download WAV</a>
            {mp3Url && <a href={mp3Url} download className="btn-ghost text-xs py-1.5">↓ Download MP3</a>}
            <button onClick={onReset} className="btn-ghost text-xs py-1.5 ml-auto">Generate again</button>
          </div>
        </div>
      )}
      {status === 'failed' && (
        <div className="p-4 rounded-xl bg-red-950/30 border border-red-800/30">
          <p className="text-sm font-medium text-red-400 mb-1">Generation failed</p>
          <p className="text-xs text-red-400/70">{error}</p>
          <button onClick={onReset} className="btn-ghost text-xs py-1.5 mt-3">Try again</button>
        </div>
      )}
    </div>
  )
}

// ── UploadZone ────────────────────────────────────────────────────────────────
export function UploadZone({ label, accept, file, onChange, hint }) {
  const inputRef = useRef()
  const [dragging, setDragging] = useState(false)
  const handleDrop = (e) => {
    e.preventDefault(); setDragging(false)
    const f = e.dataTransfer.files[0]
    if (f) onChange(f)
  }
  return (
    <div>
      {label && <p className="label">{label}</p>}
      <div
        className={`upload-zone ${dragging ? 'active' : ''}`}
        onClick={() => inputRef.current?.click()}
        onDragOver={e => { e.preventDefault(); setDragging(true) }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
      >
        <input ref={inputRef} type="file" accept={accept} className="hidden"
          onChange={e => e.target.files[0] && onChange(e.target.files[0])} />
        {file ? (
          <div className="flex items-center justify-center gap-2">
            <svg className="w-4 h-4 text-studio-accent" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2">
              <path strokeLinecap="round" strokeLinejoin="round" d="M9 19V6l12-3v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="15" r="3"/>
            </svg>
            <span className="text-sm text-studio-text font-medium">{file.name}</span>
          </div>
        ) : (
          <>
            <svg className="w-8 h-8 text-studio-muted mx-auto mb-2" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="1.5">
              <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5"/>
            </svg>
            <p className="text-sm text-studio-muted">Drop file or click to browse</p>
            {hint && <p className="text-xs text-studio-muted/60 mt-1">{hint}</p>}
          </>
        )}
      </div>
    </div>
  )
}

// ── StatusBadge ───────────────────────────────────────────────────────────────
export function StatusBadge({ status }) {
  const map = {
    queued:     <span className="badge badge-processing">⏳ Queued</span>,
    processing: <span className="badge badge-processing">⟳ Processing</span>,
    completed:  <span className="badge badge-done">✓ Completed</span>,
    failed:     <span className="badge badge-error">✕ Failed</span>,
  }
  return map[status] || null
}

// ── ModeBadge ─────────────────────────────────────────────────────────────────
export function ModeBadge({ mode }) {
  return mode === 'tts'
    ? <span className="badge-tts">Text → Voice</span>
    : <span className="badge-conversion">Voice → Voice</span>
}
