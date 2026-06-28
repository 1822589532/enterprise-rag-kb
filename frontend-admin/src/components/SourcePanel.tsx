import { Empty, Progress, Typography } from 'antd'
import { FileSearchOutlined } from '@ant-design/icons'
import type { SourceItem } from '../types'

const { Text, Paragraph } = Typography

export default function SourcePanel({ sources }: { sources: SourceItem[] }) {
  if (!sources.length) {
    return (
      <Empty
        image={<FileSearchOutlined style={{ fontSize: 48, color: 'var(--mk-text-muted)', opacity: 0.4 }} />}
        description={
          <span style={{ color: 'var(--mk-text-muted)', fontSize: 13 }}>
            提问后将在此展示引用段落
          </span>
        }
        style={{ marginTop: 60 }}
      />
    )
  }

  return (
    <>
      {sources.map((s, i) => (
        <div key={s.chunk_id || i} className="mk-source-item">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
            <Text strong style={{ fontSize: 13 }}>
              <span style={{ color: 'var(--mk-primary)', marginRight: 6 }}>[{i + 1}]</span>
              {s.doc_title || '文档'}
            </Text>
            <Text type="secondary" style={{ fontSize: 12 }}>P.{s.page}</Text>
          </div>
          <Progress
            percent={Math.round((s.score || 0) * 100)}
            size="small"
            strokeColor={{ from: '#3370FF', to: '#7f3bf5' }}
            showInfo={false}
            style={{ marginBottom: 8 }}
          />
          <Paragraph
            style={{ margin: 0, fontSize: 13, color: 'var(--mk-text-secondary)', lineHeight: 1.6 }}
            ellipsis={{ rows: 5, expandable: true, symbol: '展开' }}
          >
            {s.excerpt}
          </Paragraph>
        </div>
      ))}
    </>
  )
}
