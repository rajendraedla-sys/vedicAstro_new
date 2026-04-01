let wsInstance = null
let listeners = {}

// Format rule-grounded answer from backend
function formatAnswer(data) {
  let text = data.answer || ''
  if (data.topic && data.topic !== 'general') {
    text = `**${data.topic.charAt(0).toUpperCase() + data.topic.slice(1)}:** ${text}`
  }
  if (data.rules_count > 0) {
    text += `\n\n*Based on ${data.rules_count} classical rules*`
  }
  if (data.sources && data.sources.length > 0) {
    text += `\n*Sources: ${data.sources.slice(0, 3).join(', ')}*`
  }
  if (data.confidence) {
    text += `\n*Confidence: ${Math.round(data.confidence * 100)}%*`
  }
  return text
}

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
      else if (data.type === 'answer') {
        // Handle rule-grounded answer from 'ask' message type
        const answerText = formatAnswer(data)
        onDeclaration && onDeclaration(answerText, true)
      }
      else if (data.type === 'prediction') onPrediction && onPrediction(data.data)
      else if (data.type === 'error') onError && onError(data.content || data.message)
    } catch (e) {
      console.error('WebSocket message parse error:', e)
    }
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
