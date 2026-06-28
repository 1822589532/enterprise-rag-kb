import { useState } from 'react'
import { Button, Form, Input, message } from 'antd'
import { LockOutlined, MailOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { login } from '../api'

export default function LoginPage() {
  const nav = useNavigate()
  const [loading, setLoading] = useState(false)

  const onFinish = async (v: { email: string; password: string }) => {
    setLoading(true)
    try {
      await login(v.email, v.password)
      message.success('登录成功，欢迎使用智知库')
      nav('/dashboard')
    } catch {
      message.error('登录失败，请检查账号密码')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mk-login-page">
      <div className="mk-login-card">
        <div style={{ textAlign: 'center', marginBottom: 32 }}>
          <div
            style={{
              width: 56,
              height: 56,
              borderRadius: 14,
              background: 'var(--mk-logo-gradient)',
              display: 'inline-flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#fff',
              fontSize: 24,
              fontWeight: 700,
              marginBottom: 16,
            }}
          >
            智
          </div>
          <h1 className="mk-logo-text" style={{ fontSize: 24, margin: '0 0 8px' }}>
            智知库 ZhiZhiKB
          </h1>
          <p style={{ margin: 0, color: 'var(--mk-text-secondary)', fontSize: 14 }}>
            企业级智能知识库 · 零幻觉 · 强溯源
          </p>
        </div>

        <Form
          layout="vertical"
          onFinish={onFinish}
          initialValues={{ email: 'admin@demo.com', password: 'admin123' }}
          size="large"
        >
          <Form.Item name="email" rules={[{ required: true, message: '请输入邮箱' }]}>
            <Input prefix={<MailOutlined style={{ color: 'var(--mk-text-muted)' }} />} placeholder="邮箱" />
          </Form.Item>
          <Form.Item name="password" rules={[{ required: true, message: '请输入密码' }]}>
            <Input.Password prefix={<LockOutlined style={{ color: 'var(--mk-text-muted)' }} />} placeholder="密码" />
          </Form.Item>
          <Form.Item style={{ marginBottom: 0, marginTop: 8 }}>
            <Button type="primary" htmlType="submit" block loading={loading} style={{ height: 44, fontSize: 15 }}>
              登 录
            </Button>
          </Form.Item>
        </Form>

        <p style={{ textAlign: 'center', marginTop: 24, fontSize: 12, color: 'var(--mk-text-muted)' }}>
          演示账号 admin@demo.com · 海珠区 OPC 申报项目
        </p>
      </div>
    </div>
  )
}
