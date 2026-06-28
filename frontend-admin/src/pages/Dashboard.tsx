import { useEffect, useState } from 'react'
import { Col, Row, Tag } from 'antd'
import {
  BookOutlined,
  MessageOutlined,
  LikeOutlined,
  WarningOutlined,
  CloudUploadOutlined,
  CommentOutlined,
} from '@ant-design/icons'
import { Link } from 'react-router-dom'
import { apiGet } from '../api'

interface Stats {
  document_count: number
  conversation_count: number
  feedback_count: number
  bad_case_count: number
}

const statConfig = [
  { key: 'document_count', label: '知识文档', icon: <BookOutlined />, color: '#3370FF', bg: 'rgba(51,112,255,0.08)' },
  { key: 'conversation_count', label: '对话次数', icon: <MessageOutlined />, color: '#7f3bf5', bg: 'rgba(127,59,245,0.08)' },
  { key: 'feedback_count', label: '用户反馈', icon: <LikeOutlined />, color: '#34c724', bg: 'rgba(52,199,36,0.08)' },
  { key: 'bad_case_count', label: 'Bad Case', icon: <WarningOutlined />, color: '#ff8800', bg: 'rgba(255,136,0,0.08)' },
] as const

export default function DashboardPage() {
  const [stats, setStats] = useState<Stats>({ document_count: 0, conversation_count: 0, feedback_count: 0, bad_case_count: 0 })

  useEffect(() => {
    apiGet('/stats').then(setStats).catch(() => {})
  }, [])

  return (
    <>
      <div className="mk-welcome-banner">
        <h2 style={{ margin: '0 0 8px', fontSize: 22, fontWeight: 600 }}>欢迎使用智知库</h2>
        <p style={{ margin: 0, color: 'var(--mk-text-secondary)', fontSize: 14 }}>
          基于 RAG 的企业智能知识库 · 混合检索 · 强溯源 · 多租户安全
        </p>
        <div style={{ marginTop: 12 }}>
          <Tag className="mk-tag-blue">海珠区 OPC</Tag>
          <Tag className="mk-tag-green">零幻觉</Tag>
          <Tag style={{ background: 'rgba(127,59,245,0.12)', color: '#7f3bf5', border: 'none' }}>LiteLLM 多云</Tag>
        </div>
      </div>

      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        {statConfig.map((s) => (
          <Col xs={24} sm={12} lg={6} key={s.key}>
            <div className="mk-stat-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                  <div style={{ fontSize: 13, color: 'var(--mk-text-secondary)', marginBottom: 8 }}>{s.label}</div>
                  <div style={{ fontSize: 28, fontWeight: 700, color: 'var(--mk-text)', lineHeight: 1 }}>
                    {stats[s.key]}
                  </div>
                </div>
                <div
                  style={{
                    width: 44,
                    height: 44,
                    borderRadius: 10,
                    background: s.bg,
                    color: s.color,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: 20,
                  }}
                >
                  {s.icon}
                </div>
              </div>
            </div>
          </Col>
        ))}
      </Row>

      <h3 style={{ fontSize: 16, fontWeight: 600, marginBottom: 16 }}>快捷操作</h3>
      <Row gutter={[16, 16]}>
        <Col xs={24} sm={12} lg={8}>
          <Link to="/knowledge" className="mk-quick-action">
            <CloudUploadOutlined style={{ fontSize: 22, color: 'var(--mk-primary)', marginBottom: 8 }} />
            <div style={{ fontWeight: 600, marginBottom: 4 }}>上传知识文档</div>
            <div style={{ fontSize: 13, color: 'var(--mk-text-secondary)' }}>支持 PDF / Word / Excel / TXT</div>
          </Link>
        </Col>
        <Col xs={24} sm={12} lg={8}>
          <Link to="/chat" className="mk-quick-action">
            <CommentOutlined style={{ fontSize: 22, color: 'var(--mk-purple)', marginBottom: 8 }} />
            <div style={{ fontWeight: 600, marginBottom: 4 }}>开始智能问答</div>
            <div style={{ fontSize: 13, color: 'var(--mk-text-secondary)' }}>流式输出 · 段落级溯源</div>
          </Link>
        </Col>
        <Col xs={24} sm={12} lg={8}>
          <Link to="/audit" className="mk-quick-action">
            <BookOutlined style={{ fontSize: 22, color: '#34c724', marginBottom: 8 }} />
            <div style={{ fontWeight: 600, marginBottom: 4 }}>查看审计日志</div>
            <div style={{ fontSize: 13, color: 'var(--mk-text-secondary)' }}>问答记录 · 合规追溯</div>
          </Link>
        </Col>
      </Row>
    </>
  )
}
