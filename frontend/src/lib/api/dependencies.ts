import { apiClient } from '../api'
import type { DependencyTree, ReadingOrder, PrerequisiteAnalysis, DependencyStats } from '@/types/api'

export const dependenciesApi = {
  // Get dependency tree
  getTree: async (
    paperId: string,
    params?: { max_depth?: number; include_second_level?: boolean }
  ): Promise<DependencyTree> => {
    const response = await apiClient.get(`/api/v1/dependencies/tree/${paperId}`, { params })
    return response.data
  },

  // Extract citations
  extractCitations: async (paperId: string): Promise<{ message: string; paper_id: string }> => {
    const response = await apiClient.post(`/api/v1/dependencies/extract-citations/${paperId}`)
    return response.data
  },

  // Get reading order
  getReadingOrder: async (
    paperId: string,
    params?: { max_papers?: number }
  ): Promise<ReadingOrder> => {
    const response = await apiClient.get(`/api/v1/dependencies/reading-order/${paperId}`, { params })
    return response.data
  },

  // Get prerequisites analysis
  getPrerequisites: async (paperId: string): Promise<PrerequisiteAnalysis> => {
    const response = await apiClient.get(`/api/v1/dependencies/prerequisites/${paperId}`)
    return response.data
  },

  // Get dependency statistics
  getStats: async (paperId: string): Promise<DependencyStats> => {
    const response = await apiClient.get(`/api/v1/dependencies/stats/${paperId}`)
    return response.data
  }
}
