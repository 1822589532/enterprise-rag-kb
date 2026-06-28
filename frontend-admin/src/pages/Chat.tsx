import { useRef, useState } from 'react'
import { Button, Input, Spin, Tag, message } from 'antd'
import { SendOutlined, RobotOutlined, UserOutlined } from '@ant-design/icons'
import { fetchEventSource } from '@microsoft/fetch-event-source'
import SourcePanel from '../components/SourcePanel'
import { getToken, KB_ID } from '../api'
import type { SourceItem } from '../types'

interface Message {
  role: 'user' | 'assistant'
  content: string
  refused?: boolean
  route?: string
}

export default function ChatPage() {
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const [sources, setSources] = useState<SourceItem[]>([])
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  const scrollBottom = () => setTimeout(() => bottomRef.current?.scrollIntoView({ behavior: 'smooth' }), 80)

  const send = async () => {
    const q = input.trim()
    if (!q || loading) return

    setInput('')
    setMessages((m) => [...m, { role: 'user', content: q }])
    setSources([])
    setLoading(true)
    scrollBottom()

    let answer = ''
    let refused = false
    let route = 'general'

    try {
      await fetchEventSource('/api/v1/chat/completions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${getToken()}`,
        },
        body: JSON.stringify({ message: q, knowledge_base_id: KB_ID, stream: true }),
        onmessage(ev) {
          if (!ev.data) return
          const data = JSON.parse(ev.data)
          if (ev.event === 'token') answer += data
          if (ev.event === 'source') setSources((s) => [...s, data])
          if (ev.event === 'refusal') {
            answer = data.message
            refused = true
          }
          if (ev.event === 'done') {
            answer = data.answer || answer
            refused = data.refused ?? refused
            route = data.route || route
            if (data.sources) setSources(data.sources)
          }
        },
      })

      setMessages((m) => [...m, { role: 'assistant', content: answer, refused, route }])
    } catch {
      message.error('问答请求失败')
      setMessages((m) => [...m, { role: 'assistant', content: '请求失败，请稍后重试', refused: true }])
    } finally {
      setLoading(false)
      scrollBottom()
    }
  }

  return (
    <div className="mk-chat-wrap">
      <div className="mk-chat-main">
        <div style={{ padding: '12px 24px', borderBottom: '1px solid var(--mk-border)', background: 'rgba(255,255,255,0.7)' }}>
          <span style={{ fontWeight: 600 }}>智能问答</span>
          <span style={{ marginLeft: 12, fontSize: 13, color: 'var(--mk-text-secondary)' }}>
            基于知识库检索 · 流式输出 · 段落溯源
          </span>
        </div>

        <div className="mk-chat-messages">
          {messages.length === 0 && !loading && (
            <div style={{ textAlign: 'center', paddingTop: 80, color: 'var(--mk-text-muted)' }}>
              <RobotOutlined style={{ fontSize: 48, color: 'var(--mk-primary)', opacity: 0.4, marginBottom: 16 }} />
              <p style={{ fontSize: 15 }}>你好，我是智知库助手</p>
              <p style={{ fontSize: 13 }}>请先上传知识文档，然后在此提问</p>
            </div>
          )}

          {messages.map((msg, i) => (
            <div key={i} className={`mk-msg-row ${msg.role}`}>
              {msg.role === 'assistant' && (
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 6, fontSize: 12, color: 'var(--mk-text-muted)' }}>
                  <RobotOutlined /> 智知库
                  {msg.route && msg.route !== 'general' && (
                    <Tag className="mk-tag-blue" style={{ marginLeft: 4 }}>{msg.route}</Tag>
                  )}
                </div>
              )}
              <div
                className={
                  msg.role === 'user'
                    ? 'mk-bubble-user'
                    : `mk-bubble-assistant${msg.refused ? ' mk-bubble-refusal' : ''}`
                }
              >
                {msg.content}
              </div>
            </div>
          ))}

          {loading && (
            <div className="mk-msg-row assistant">
              <Spin size="small" />
              <span style={{ marginLeft: 8, color: 'var(--mk-text-muted)', fontSize: 13 }}>正在检索知识库...</span>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div className="mk-chat-input-bar">
          <div style={{ display: 'flex', gap: 12, alignItems: 'flex-end' }}>
            <Input.TextArea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="输入你的问题，Enter 发送..."
              autoSize={{ minRows: 1, maxRows: 4 }}
              onPressEnter={(e) => {
                if (!e.shiftKey) {
                  e.preventDefault()
                  send()
                }
              }}
              style={{ borderRadius: 10, padding: '10px 14px' }}
            />
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={send}
              loading={loading}
              style={{ height: 42, width: 42, borderRadius: 10 }}
            />
          </div>
        </div>
      </div>

      <aside className="mk-source-panel">
        <div className="mk-source-header">引用来源</div>
        <div className="mk-source-body">
          <SourcePanel sources={sources} />
        </div>
      </aside>
    </div>
  )
}
