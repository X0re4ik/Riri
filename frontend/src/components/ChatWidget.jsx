import { useState, useRef, useEffect } from 'react'
import './ChatWidget.css'

function generateThreadId() {
  return crypto.randomUUID()
}

async function sendMessage(message, threadId) {
  const res = await fetch('/chat/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, thread_id: threadId }),
  })
  if (!res.ok) throw new Error(`Ошибка сервера: ${res.status}`)
  return res.json()
}

export default function ChatWidget() {
  const [open, setOpen] = useState(false)
  const [threadId, setThreadId] = useState(generateThreadId)
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [pulsing, setPulsing] = useState(false)
  const messagesEndRef = useRef(null)
  const pulseTimerRef = useRef(null)

  useEffect(() => {
    if (open) messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, open])

  useEffect(() => {
    if (open) return

    function schedulePulse() {
      const delay = (10 + Math.random() * 10) * 1000
      pulseTimerRef.current = setTimeout(() => {
        setPulsing(true)
        setTimeout(() => {
          setPulsing(false)
          schedulePulse()
        }, 2000)
      }, delay)
    }

    schedulePulse()
    return () => clearTimeout(pulseTimerRef.current)
  }, [open])

  function handleRefresh() {
    setThreadId(generateThreadId())
    setMessages([])
  }

  async function handleSend() {
    const text = input.trim()
    if (!text || loading) return

    setMessages(prev => [...prev, { role: 'user', text }])
    setInput('')
    setLoading(true)

    try {
      const data = await sendMessage(text, threadId)
      setMessages(prev => [...prev, { role: 'bot', text: data.reply }])
    } catch (e) {
      setMessages(prev => [...prev, { role: 'bot', text: `Ошибка: ${e.message}`, error: true }])
    } finally {
      setLoading(false)
    }
  }

  function handleKeyDown(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <>
      {open && <div className="chat-overlay" onClick={() => setOpen(false)} />}

      <div className="chat-root">
        {open && (
          <div className="chat-panel">
            <div className="chat-panel__header">
              <img src="/fox.png" alt="Givi" className="chat-panel__avatar" />
              <div className="chat-panel__header-info">
                <span className="chat-panel__title">Givi</span>
                <span className="chat-panel__thread">тред: {threadId.slice(0, 8)}…</span>
              </div>
              <button
                className="chat-panel__refresh"
                onClick={handleRefresh}
                title="Новый тред"
              >
                ↺
              </button>
              <button className="chat-panel__close" onClick={() => setOpen(false)}>✕</button>
            </div>

            <div className="chat-panel__messages">
              {messages.length === 0 && (
                <p className="chat-panel__empty">Задайте вопрос о сотруднике</p>
              )}
              {messages.map((msg, i) => (
                <div
                  key={i}
                  className={`chat-msg chat-msg--${msg.role}${msg.error ? ' chat-msg--error' : ''}`}
                >
                  {msg.text}
                </div>
              ))}
              {loading && (
                <div className="chat-msg chat-msg--bot chat-msg--loading">
                  <span /><span /><span />
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            <div className="chat-panel__input-row">
              <textarea
                className="chat-panel__input"
                placeholder="Введите сообщение…"
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                rows={1}
              />
              <button
                className="chat-panel__send"
                onClick={handleSend}
                disabled={loading || !input.trim()}
              >
                →
              </button>
            </div>
          </div>
        )}

        <div className={`chat-fab-wrapper${pulsing ? ' chat-fab-wrapper--pulsing' : ''}`}>
          {pulsing && (
            <div className="chat-fab-tooltip">Готов помочь с признаками сотрудника!</div>
          )}
          <button className="chat-fab" onClick={() => setOpen(o => !o)} title="Открыть чат">
            <img src="/fox.png" alt="Givi" />
          </button>
        </div>
      </div>
    </>
  )
}
