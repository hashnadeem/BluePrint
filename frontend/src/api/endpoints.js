import client from './client'

export const authApi = {
  login: (email, password) => client.post('/api/auth/login', { email, password }),
  register: (name, email, password, role = 'member') =>
    client.post('/api/users', { name, email, password, role }),
  me: () => client.get('/api/auth/me'),
}

export const projectsApi = {
  list: (params = {}) => client.get('/api/projects', { params }),
  get: (id) => client.get(`/api/projects/${id}`),
  create: (data) => client.post('/api/projects', data),
  update: (id, data) => client.patch(`/api/projects/${id}`, data),
  remove: (id) => client.delete(`/api/projects/${id}`),
  report: (id) => client.get(`/api/projects/${id}/report`),
}

export const tasksApi = {
  list: (params = {}) => client.get('/api/tasks', { params }),
  get: (id) => client.get(`/api/tasks/${id}`),
  create: (data) => client.post('/api/tasks', data),
  update: (id, data) => client.patch(`/api/tasks/${id}`, data),
  remove: (id) => client.delete(`/api/tasks/${id}`),
}

export const commentsApi = {
  list: (taskId) => client.get(`/api/tasks/${taskId}/comments`),
  create: (taskId, data) => client.post(`/api/tasks/${taskId}/comments`, data),
  remove: (id) => client.delete(`/api/comments/${id}`),
}

export const usersApi = {
  list: () => client.get('/api/users'),
}

export const adminApi = {
  summary: () => client.get('/api/admin/summary'),
  auditLog: () => client.get('/api/admin/audit-log'),
  users: () => client.get('/api/admin/users'),
  deleteUser: (id) => client.delete(`/api/admin/users/${id}`),
}
