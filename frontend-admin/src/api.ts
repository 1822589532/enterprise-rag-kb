const API = '/api/v1'
const KB_ID = '22222222-2222-2222-2222-222222222222'

export function getToken(): string | null {
  return localStorage.getItem('token')
}

export async function login(email: string, password: string) {
  const res = await fetch(`${API}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password, tenant_slug: 'demo' }),
  })
  if (!res.ok) throw new Error('登录失败')
  const data = await res.json()
  localStorage.setItem('token', data.access_token)
  return data
}

export async function apiGet(path: string) {
  const res = await fetch(`${API}${path}`, {
    headers: { Authorization: `Bearer ${getToken()}` },
  })
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export async function apiUpload(file: File) {
  const form = new FormData()
  form.append('file', file)
  form.append('knowledge_base_id', KB_ID)
  const res = await fetch(`${API}/documents/upload`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${getToken()}` },
    body: form,
  })
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export { API, KB_ID }
