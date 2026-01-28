import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || ''

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const projectsApi = {
  list: () => api.get('/api/projects'),
  get: (id: number) => api.get(`/api/projects/${id}`),
  create: (data: { name: string; description: string }) => api.post('/api/projects', data),
  delete: (id: number) => api.delete(`/api/projects/${id}`)
}

export const modulesApi = {
  runDiscovery: (projectId: number, description: string) =>
    api.post('/api/modules/m0/discovery', { project_id: projectId, description }),
  runCodegen: (projectId: number) =>
    api.post('/api/modules/m1/codegen', { project_id: projectId }),
  runUX: (projectId: number) =>
    api.post('/api/modules/m2/ux', { project_id: projectId }),
  runExport: (projectId: number, platforms: string[]) =>
    api.post('/api/modules/m2/export', { project_id: projectId, platforms })
}
