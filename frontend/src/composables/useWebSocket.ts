import { ref, onUnmounted } from 'vue'

export function useWebSocket() {
  const ws = ref<WebSocket | null>(null)
  const connected = ref(false)
  const messageHandlers: Array<(data: any) => void> = []

  function connect(conversationId: number) {
    const token = localStorage.getItem('token')
    if (!token) return

    // 通过 Vite 代理 → ws://localhost:5173/ws/... → localhost:8000/ws/...
    const url = `ws://localhost:5173/ws/chat/${conversationId}?token=${encodeURIComponent(token)}`

    disconnect() // 先断开旧连接
    ws.value = new WebSocket(url)

    ws.value.onopen = () => {
      connected.value = true
    }

    ws.value.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        messageHandlers.forEach((h) => h(data))
      } catch {
        // ignore malformed messages
      }
    }

    ws.value.onclose = () => {
      connected.value = false
    }

    ws.value.onerror = () => {
      connected.value = false
    }
  }

  function send(data: Record<string, any>) {
    if (ws.value && connected.value) {
      ws.value.send(JSON.stringify(data))
    }
  }

  function onMessage(handler: (data: any) => void) {
    messageHandlers.push(handler)
    // 返回取消订阅函数
    return () => {
      const idx = messageHandlers.indexOf(handler)
      if (idx >= 0) messageHandlers.splice(idx, 1)
    }
  }

  function disconnect() {
    if (ws.value) {
      ws.value.close()
      ws.value = null
    }
    connected.value = false
  }

  onUnmounted(() => {
    disconnect()
  })

  return { ws, connected, connect, send, onMessage, disconnect }
}
