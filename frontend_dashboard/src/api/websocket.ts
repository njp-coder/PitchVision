import { useEffect, useRef } from 'react'
import type { WsMessage } from '../types/api'

export function useAnalysisWebSocket(
  jobId: string | null,
  onMessage: (msg: WsMessage) => void,
) {
  const wsRef = useRef<WebSocket | null>(null)

  useEffect(() => {
    if (!jobId) return

    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws'
    const url = `${protocol}://${window.location.host}/ws/jobs/${jobId}/live`
    const ws = new WebSocket(url)
    wsRef.current = ws

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data) as WsMessage
        onMessage(msg)
      } catch {
        // ignore malformed messages
      }
    }

    return () => {
      ws.close()
    }
  }, [jobId, onMessage])

  return wsRef
}
