import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { dependenciesApi } from '@/lib/api/dependencies'
import { queryKeys } from '@/lib/react-query'

export function useDependencyTree(
  paperId: string,
  options?: { max_depth?: number; include_second_level?: boolean }
) {
  return useQuery({
    queryKey: queryKeys.dependencies.tree(paperId),
    queryFn: () => dependenciesApi.getTree(paperId, options),
    enabled: !!paperId,
    staleTime: 10 * 60 * 1000, // 10 minutes - dependency trees don't change often
  })
}

export function useReadingOrder(paperId: string, maxPapers?: number) {
  return useQuery({
    queryKey: queryKeys.dependencies.order(paperId),
    queryFn: () => dependenciesApi.getReadingOrder(paperId, { max_papers: maxPapers }),
    enabled: !!paperId,
    staleTime: 10 * 60 * 1000,
  })
}

export function usePrerequisites(paperId: string) {
  return useQuery({
    queryKey: queryKeys.dependencies.prerequisites(paperId),
    queryFn: () => dependenciesApi.getPrerequisites(paperId),
    enabled: !!paperId,
    staleTime: 10 * 60 * 1000,
  })
}

export function useDependencyStats(paperId: string) {
  return useQuery({
    queryKey: queryKeys.dependencies.stats(paperId),
    queryFn: () => dependenciesApi.getStats(paperId),
    enabled: !!paperId,
  })
}

export function useExtractCitations() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: (paperId: string) => dependenciesApi.extractCitations(paperId),
    onSuccess: (_, paperId) => {
      // Invalidate all dependency-related queries for this paper
      queryClient.invalidateQueries({ queryKey: queryKeys.dependencies.all(paperId) })
      // Also invalidate the paper details to update the dependencies_extracted flag
      queryClient.invalidateQueries({ queryKey: queryKeys.papers.detail(paperId) })
    },
  })
}
