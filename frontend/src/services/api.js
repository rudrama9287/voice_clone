import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

api.interceptors.request.use(cfg => {
  const token = localStorage.getItem('token')
  if (token) cfg.headers.Authorization = `Bearer ${token}`
  return cfg
})

api.interceptors.response.use(
  r => r,
  err => {
    if (err.response?.status === 401) {
      localStorage.clear()
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

export const authAPI = {
  register: (name, email, password) => api.post('/v1/auth/register', { name, email, password }),
  login:    (email, password)       => api.post('/v1/auth/login',    { email, password }),
  profile:  ()                      => api.get('/v1/auth/profile'),
}

export const voicesAPI = {
  upload: (fd)  => api.post('/v1/voices/upload', fd),
  list:   ()    => api.get('/v1/voices/'),
  rename: (id, name) => api.patch(`/v1/voices/${id}/rename`, { name }),
  delete: (id)  => api.delete(`/v1/voices/${id}`),
}

export const generateAPI = {
  tts:        (data) => api.post('/v1/generate/text-to-voice', data),
  conversion: (fd)   => api.post('/v1/generate/voice-to-voice', fd),
  status:     (id)   => api.get(`/v1/generate/status/${id}`),
}

export const historyAPI = {
  list:   (skip = 0, limit = 50) => api.get(`/v1/history/?skip=${skip}&limit=${limit}`),
  delete: (id) => api.delete(`/v1/history/${id}`),
}

export default api
