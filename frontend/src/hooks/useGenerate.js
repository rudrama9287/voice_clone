import { useState, useRef, useCallback } from 'react'
import { generateAPI } from '../services/api'

export function useGenerate() {
  const [state, setState] = useState({
    status: null, wavUrl: null, mp3Url: null, error: null, genId: null
  })
  const pollRef = useRef(null)

  const stopPoll = () => { clearInterval(pollRef.current); pollRef.current = null }

  const startPoll = useCallback((genId) => {
    setState({ status: 'queued', wavUrl: null, mp3Url: null, error: null, genId })
    pollRef.current = setInterval(async () => {
      try {
        const { data } = await generateAPI.status(genId)
        if (data.status === 'completed') {
          stopPoll()
          setState({ status: 'completed', wavUrl: data.wav_url, mp3Url: data.mp3_url, error: null, genId })
        } else if (data.status === 'failed') {
          stopPoll()
          setState({ status: 'failed', wavUrl: null, mp3Url: null, error: data.error_message || 'Generation failed', genId })
        } else {
          setState(s => ({ ...s, status: data.status }))
        }
      } catch {
        stopPoll()
        setState(s => ({ ...s, status: 'failed', error: 'Connection lost' }))
      }
    }, 2500)
  }, [])

  const reset = useCallback(() => {
    stopPoll()
    setState({ status: null, wavUrl: null, mp3Url: null, error: null, genId: null })
  }, [])

  return { ...state, startPoll, reset }
}
