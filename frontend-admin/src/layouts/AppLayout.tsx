import { Avatar, Dropdown, Layout } from 'antd'
import {
  AuditOutlined,
  BookOutlined,
  HomeOutlined,
  LogoutOutlined,
  MessageOutlined,
  UserOutlined,
} from '@ant-design/icons'
import { Link, Navigate, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { getToken } from '../api'

const navItems = [
  { key: '/dashboard', label: '首页', icon: <HomeOutlined /> },
  { key: '/knowledge', label: '知识库', icon: <BookOutlined /> },
  { key: '/chat', label: '问答对话', icon: <MessageOutlined /> },
  { key: '/audit', label: '审计日志', icon: <AuditOutlined /> },
]

export default function AppLayout() {
  const location = useLocation()
  const navigate = useNavigate()

  if (!getToken()) return <Navigate to="/login" replace />

  const logout = () => {
    localStorage.removeItem('token')
    navigate('/login')
  }

  const isChat = location.pathname.startsWith('/chat')

  return (
    <Layout style={{ minHeight: '100vh', background: 'var(--mk-bg)' }}>
      <header
        style={{
          height: 'var(--mk-header-height)',
          background: 'var(--mk-header-gradient)',
          borderBottom: '1px solid rgba(51,112,255,0.12)',
          display: 'flex',
          alignItems: 'center',
          padding: '0 24px',
          position: 'sticky',
          top: 0,
          zIndex: 100,
        }}
      >
        <Link to="/dashboard" style={{ display: 'flex', alignItems: 'center', gap: 10, textDecoration: 'none', marginRight: 32 }}>
          <div
            style={{
              width: 32,
              height: 32,
              borderRadius: 8,
              background: 'var(--mk-logo-gradient)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#fff',
              fontWeight: 700,
              fontSize: 14,
            }}
          >
            智
          </div>
          <span className="mk-logo-text">智知库 ZhiZhiKB</span>
        </Link>

        <nav style={{ display: 'flex', gap: 4, flex: 1 }}>
          {navItems.map((item) => (
            <Link
              key={item.key}
              to={item.key}
              className={`mk-nav-item${location.pathname.startsWith(item.key) ? ' active' : ''}`}
            >
              {item.icon}
              {item.label}
            </Link>
          ))}
        </nav>

        <Dropdown
          menu={{
            items: [
              { key: 'logout', icon: <LogoutOutlined />, label: '退出登录', onClick: logout },
            ],
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
            <Avatar size={32} style={{ background: 'var(--mk-avatar-gradient)' }} icon={<UserOutlined />} />
            <span style={{ fontSize: 13, color: 'var(--mk-text-secondary)' }}>管理员</span>
          </div>
        </Dropdown>
      </header>

      <main style={isChat ? { padding: 0 } : undefined}>
        {isChat ? <Outlet /> : (
          <div className="mk-page">
            <Outlet />
          </div>
        )}
      </main>
    </Layout>
  )
}
