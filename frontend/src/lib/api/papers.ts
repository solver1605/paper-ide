import { apiClient } from '../api'
import type { Paper, PaperCreate, PaperListResponse } from '@/types/api'

export const papersApi = {
  // List papers with pagination and search
  list: async (params?: {
    page?: number
    size?: number
    search?: string
    processed?: boolean
  }): Promise<PaperListResponse> => {
    const response = await apiClient.get('/api/v1/papers/', { params })
    return response.data
  },

  // Get single paper by ID
  get: async (id: string): Promise<Paper> => {
    const response = await apiClient.get(`/api/v1/papers/${id}`)
    return response.data
  },

  // Create new paper
  create: async (paper: PaperCreate): Promise<Paper> => {
    const response = await apiClient.post('/api/v1/papers/', paper)
    return response.data
  },

  // Upload PDF
  upload: async (file: File, metadata?: { title?: string; authors?: string }): Promise<{ paper_id: string; message: string }> => {
    const formData = new FormData()
    formData.append('file', file)
    if (metadata?.title) formData.append('title', metadata.title)
    if (metadata?.authors) formData.append('authors', metadata.authors)

    const response = await apiClient.post('/api/v1/papers/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  },

  // Get paper by arXiv ID
  getByArxiv: async (arxivId: string): Promise<Paper> => {
    const response = await apiClient.get(`/api/v1/papers/arxiv/${arxivId}`)
    return response.data
  },

  // Process paper with AI
  process: async (id: string): Promise<{ message: string; paper_id: string }> => {
    const response = await apiClient.post(`/api/v1/papers/${id}/process`)
    return response.data
  },

  // Delete paper
  delete: async (id: string): Promise<{ message: string }> => {
    const response = await apiClient.delete(`/api/v1/papers/${id}`)
    return response.data
  }
}
