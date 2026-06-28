import { useEffect, useState } from 'react'
import { Table, Tag } from 'antd'
import { apiGet } from '../api'

interface LogRow {
  id: string
  action: string
  question?: string
  answer?: string
  created_at?: string
}

export default function AuditPage() {
  const [logs, setLogs] = useState<LogRow[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiGet('/audit/logs')
      .then(setLogs)
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  return (
    <>
      <h1 className="mk-page-title">审计日志</h1>
      <p className="mk-page-desc">记录所有问答交互，满足企业合规与数据安全要求</p>

      <div className="mk-card" style={{ overflow: 'hidden' }}>
        <Table
          rowKey="id"
          loading={loading}
          dataSource={logs}
          pagination={{ pageSize: 15, showTotal: (t) => `共 ${t} 条` }}
          columns={[
            {
              title: '动作',
              dataIndex: 'action',
              width: 90,
              render: (v: string) => <Tag className="mk-tag-blue">{v}</Tag>,
            },
            { title: '用户问题', dataIndex: 'question', ellipsis: true },
            { title: '系统回答', dataIndex: 'answer', ellipsis: true },
            { title: '时间', dataIndex: 'created_at', width: 190 },
          ]}
        />
      </div>
    </>
  )
}
