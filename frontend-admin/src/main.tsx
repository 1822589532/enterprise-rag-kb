import React from 'react'
import ReactDOM from 'react-dom/client'
import { ConfigProvider } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import App from './App'
import './theme/maxkb.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ConfigProvider
      locale={zhCN}
      theme={{
        token: {
          colorPrimary: '#3370FF',
          colorLink: '#3370FF',
          colorSuccess: '#34c724',
          colorWarning: '#ff8800',
          colorError: '#f54a45',
          borderRadius: 8,
          colorBgLayout: '#f5f6f7',
          colorText: '#1f2329',
          colorTextSecondary: '#646a73',
          fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'PingFang SC', 'Microsoft YaHei', sans-serif",
        },
        components: {
          Button: { primaryShadow: '0 2px 6px rgba(51,112,255,0.25)' },
          Table: { headerBg: '#fafbfc', headerColor: '#646a73' },
          Menu: { itemBorderRadius: 8 },
        },
      }}
    >
      <App />
    </ConfigProvider>
  </React.StrictMode>,
)
