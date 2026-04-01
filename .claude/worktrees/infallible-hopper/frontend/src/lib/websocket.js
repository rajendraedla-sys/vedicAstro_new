let wsInstance = null
let listeners = {}

export function getWsUrl() {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = window.location.host
  return `${protocol}//${host}/ws/session/stream`
}

export function connectWs(onToken, onTrustUpdate, onDeclaration, onPrediction, onError) {
  if (wsInstance && wsInstance.readyState === WebSocket.OPEN) return wsInstance

  const ws = new WebSocket(getWsUrl())

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      if (data.type === 'token') onToken && onToken(data.content)
      else if (data.type === 'trust_update') onTrustUpdate && onTrustUpdate(data.score)
      else if (data.type === 'declaration') onDeclaration && onDeclaration(data.content, data.final)
      else if (data.type === 'prediction') onPrediction && onPrediction(data.data)
      else if (data.type === 'error') onError && onError(data.content)
    } catch (e) {}
  }

  ws.onerror = () => onError && onError('Connection error')
  ws.onclose = () => { wsInstance = null }

  wsInstance = ws
  return ws
}

export function sendWsMessage(ws, message) {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify(message))
    return true
  }
  return false
}

export function closeWs() {
  if (wsInstance) {
    wsInstance.close()
    wsInstance = null
  }
}
