import { QueryClient } from '@tanstack/react-query'

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 2,
      retryDelay: attemptIndex => Math.min(1000 * 2 ** attemptIndex, 30000),
      staleTime: 5 * 60 * 1000, // 5 minutes
      gcTime: 10 * 60 * 1000, // 10 minutes
      refetchOnWindowFocus: false,
    },
    mutations: {
      retry: 1,
    }
  }
})

// Query keys for consistency
export const queryKeys = {
  papers: {
    all: ['papers'] as const,
    lists: () => [...queryKeys.papers.all, 'list'] as const,
    list: (filters: Record<string, unknown>) => 
      [...queryKeys.papers.lists(), { filters }] as const,
    details: () => [...queryKeys.papers.all, 'detail'] as const,
    detail: (id: string) => [...queryKeys.papers.details(), id] as const,
  },
  dependencies: {
    all: (paperId: string) => ['dependencies', paperId] as const,
    tree: (paperId: string) => [...queryKeys.dependencies.all(paperId), 'tree'] as const,
    order: (paperId: string) => [...queryKeys.dependencies.all(paperId), 'order'] as const,
    stats: (paperId: string) => [...queryKeys.dependencies.all(paperId), 'stats'] as const,
    prerequisites: (paperId: string) => [...queryKeys.dependencies.all(paperId), 'prerequisites'] as const,
  }
}
