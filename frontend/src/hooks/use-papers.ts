import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { papersApi } from '@/lib/api/papers'
import { queryKeys } from '@/lib/react-query'
import type { PaperCreate } from '@/types/api'

export function usePapers(params?: { 
  page?: number
  size?: number
  search?: string
  processed?: boolean
}) {
  return useQuery({
    queryKey: queryKeys.papers.list(params || {}),
    queryFn: () => papersApi.list(params),
    placeholderData: (previousData) => previousData,
  })
}

export function usePaper(id: string) {
  return useQuery({
    queryKey: queryKeys.papers.detail(id),
    queryFn: () => papersApi.get(id),
    enabled: !!id,
  })
}

export function useCreatePaper() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: (paper: PaperCreate) => papersApi.create(paper),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.papers.all })
    },
  })
}

export function useUploadPaper() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: ({ file, metadata }: {
      file: File
      metadata?: { title?: string; authors?: string }
    }) => papersApi.upload(file, metadata),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.papers.all })
    },
  })
}

export function useProcessPaper() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: (id: string) => papersApi.process(id),
    onSuccess: (_, paperId) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.papers.detail(paperId) })
      queryClient.invalidateQueries({ queryKey: queryKeys.papers.all })
    },
  })
}

export function useDeletePaper() {
  const queryClient = useQueryClient()
  
  return useMutation({
    mutationFn: (id: string) => papersApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.papers.all })
    },
  })
}
