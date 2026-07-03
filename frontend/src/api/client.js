import axios from 'axios'

export const BACKENDS = {
  fastapi: {
    label: 'FastAPI',
    baseURL: import.meta.env.VITE_FASTAPI_API_URL || 'http://localhost:8000',
  },
  flask: {
    label: 'Flask',
    baseURL: import.meta.env.VITE_FLASK_API_URL || 'http://localhost:5000',
  },
}

const STORAGE_KEY_BACKEND = 'bp_backend'
const STORAGE_KEY_TOKEN = 'bp_token'

export function getSelectedBackend() {
  return localStorage.getItem(STORAGE_KEY_BACKEND) || 'fastapi'
}

export function setSelectedBackend(key) {
  localStorage.setItem(STORAGE_KEY_BACKEND, key)
}

export function getToken() {
  return localStorage.getItem(STORAGE_KEY_TOKEN)
}

export function setToken(token) {
  if (token) localStorage.setItem(STORAGE_KEY_TOKEN, token)
  else localStorage.removeItem(STORAGE_KEY_TOKEN)
}

const client = axios.create()

client.interceptors.request.use((config) => {
  const backendKey = getSelectedBackend()
  config.baseURL = BACKENDS[backendKey].baseURL
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

client.interceptors.response.use(
  (response) => response,
  (error) => {
    // Normalize error shape: our backend envelope is {success, message, errors}
    const status = error.response?.status
    const body = error.response?.data
    const message = body?.message || error.message || 'Something went wrong'
    const errors = body?.errors || null

    if (status === 401) {
      setToken(null)
    }

    return Promise.reject({ status, message, errors, raw: error })
  }
)

export default client
