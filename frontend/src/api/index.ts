import axios from 'axios'

const http = axios.create({
  baseURL: 'http://127.0.0.1:8000',
  timeout: 300000, // OCR 和 LLM 生成较慢，超时放宽到 5 分钟
})

export const uploadFile = (file: File) => {
  const form = new FormData()
  form.append('file', file)
  return http.post('/upload', form)
}

export const askQuestion = (question: string) => http.post('/ask', { question })

export const getDocuments = () => http.get('/documents')

export const askAgent = (question: string) => http.post('/ask_agent', { question })