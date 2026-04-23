import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 300000, // LLM 调用可能较慢
})

export default api
