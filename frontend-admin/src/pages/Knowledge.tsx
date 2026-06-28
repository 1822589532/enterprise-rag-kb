import { useEffect, useState } from 'react'
import { Button, Table, Tag, Upload, message } from 'antd'
import { InboxOutlined, ReloadOutlined, FileTextOutlined } from '@ant-design/icons'
import type { UploadProps } from 'antd'
import { apiGet, apiUpload } from '../api'

const { Dragger } = Upload

interface DocRow {
  id: string
  filename: string
  status: string
  chunk_count: number
  page_count: number
  created_at?: string
}

const statusMap: Record<string, { text: string; cls: string }> = {
  done: { text: '已完成', cls: 'mk-tag-green' },
  processing: { text: '处理中', cls: 'mk-tag-orange' },
  pending: { text: '等待中', cls: 'mk-tag-blue' },
  failed: { text: '失败', cls: '' },
}

function StatusTag({ status }: { status: string }) {
  const m = statusMap[status] || { text: status, cls: 'mk-tag-blue' }
  if (status === 'failed') return <Tag color="error">{m.text}</Tag>
  return <Tag className={m.cls}>{m.text}</Tag>
}

export default function KnowledgePage() {
  const [docs, setDocs] = useState<DocRow[]>([])
  const [loading, setLoading] = useState(false)

  const load = () => {
    setLoading(true)
    apiGet('/documents')
      .then(setDocs)
      .catch(() => message.error('加载失败'))
      .finally(() => setLoading(false))
  }

  useEffect(() => { load() }, [])

  const uploadProps: UploadProps = {
    accept: '.pdf,.docx,.xlsx,.txt',
    showUploadList: false,
    multiple: false,
    customRequest: async ({ file, onSuccess, onError }) => {
      try {
        await apiUpload(file as File)
        message.success('文档上传成功，正在解析入库')
        load()
        onSuccess?.({})
      } catch (e) {
        message.error('上传失败')
        onError?.(e as Error)
      }
    },
  }

  return (
    <>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 20 }}>
        <div>
          <h1 className="mk-page-title">知识库</h1>
          <p className="mk-page-desc">上传企业文档，自动解析、分块、向量化，为智能问答提供知识来源</p>
        </div>
        <Button icon={<ReloadOutlined />} onClick={load} loading={loading}>
          刷新
        </Button>
      </div>

      <div className="mk-card" style={{ padding: 24, marginBottom: 20 }}>
        <Dragger {...uploadProps} className="mk-upload-dragger">
          <p className="ant-upload-drag-icon">
            <InboxOutlined style={{ color: 'var(--mk-primary)', fontSize: 48 }} />
          </p>
          <p style={{ fontSize: 16, fontWeight: 500, color: 'var(--mk-text)' }}>
            点击或拖拽文件到此区域上传
          </p>
          <p style={{ color: 'var(--mk-text-secondary)', fontSize: 13 }}>
            支持 PDF、DOCX、XLSX、TXT · 自动 OCR 与分块向量化
          </p>
        </Dragger>
      </div>

      <div className="mk-card" style={{ overflow: 'hidden' }}>
        <div style={{ padding: '16px 20px', borderBottom: '1px solid var(--mk-border)', fontWeight: 600 }}>
          文档列表
        </div>
        <Table
          rowKey="id"
          loading={loading}
          dataSource={docs}
          pagination={{ pageSize: 10, showTotal: (t) => `共 ${t} 条` }}
          columns={[
            {
              title: '文件名',
              dataIndex: 'filename',
              render: (v: string) => (
                <span>
                  <FileTextOutlined style={{ marginRight: 8, color: 'var(--mk-primary)' }} />
                  {v}
                </span>
              ),
            },
            {
              title: '状态',
              dataIndex: 'status',
              width: 100,
              render: (s: string) => <StatusTag status={s} />,
            },
            { title: '分段数', dataIndex: 'chunk_count', width: 90 },
            { title: '页数', dataIndex: 'page_count', width: 80 },
            { title: '上传时间', dataIndex: 'created_at', width: 180 },
          ]}
        />
      </div>
    </>
  )
}
