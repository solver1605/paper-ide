// Base Types
export interface ApiResponse<T> {
  data: T
  message?: string
  timestamp: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
  pages: number
}

// Paper Types
export interface Paper {
  id: string
  title: string
  authors: string[]
  abstract: string
  arxiv_id?: string
  venue?: string
  created_at: string
  processed: boolean
  dependencies_extracted: boolean
  summary?: string
  key_insights?: string[]
  methodology?: string
}

export interface PaperCreate {
  title: string
  authors: string[]
  abstract: string
  arxiv_id?: string
  venue?: string
  full_text?: string
}

export interface PaperListResponse {
  papers: Paper[]
  total: number
  page: number
  size: number
}

// Dependency Types
export interface DependencyNode {
  id: string
  title: string
  authors: string[]
  year?: number
  type: 'root' | 'dependency' | 'second_level_dependency'
  importance_score: number
  is_prerequisite: boolean
}

export interface DependencyEdge {
  source: string
  target: string
  relationship_type: 'citation' | 'builds_upon' | 'extends' | 'prerequisite'
  importance_score: number
  is_prerequisite: boolean
  context?: string
  concept_similarity: number
}

export interface DependencyTree {
  paper_id: string
  nodes: DependencyNode[]
  edges: DependencyEdge[]
  reading_order: string[]
  insights: {
    total_dependencies: number
    prerequisite_count: number
    key_foundational_papers: Array<{
      id: string
      title: string
      importance: number
      context: string
    }>
    reading_complexity: 'low' | 'medium' | 'high'
  }
}

export interface ReadingOrder {
  paper_id: string
  reading_order: Array<{
    paper_id: string
    title: string
    is_prerequisite: boolean
    importance_score: number
  }>
  total_papers: number
  complexity: 'low' | 'medium' | 'high'
}

export interface PrerequisiteAnalysis {
  paper_id: string
  prerequisites: DependencyNode[]
  reading_complexity: 'low' | 'medium' | 'high'
  estimated_reading_time: number
}

export interface DependencyStats {
  paper_id: string
  direct_dependencies: number
  papers_depending_on_this: number
  prerequisites: number
  processed: boolean
}

// Error Types
export interface ErrorResponse {
  detail: string
  code?: string
  timestamp?: string
}

// Chat Types (for future implementation)
export interface ChatSession {
  id: string
  paper_id?: string
  created_at: string
  updated_at: string
}

export interface ChatMessage {
  id: string
  session_id: string
  content: string
  role: 'user' | 'assistant'
  timestamp: string
  citations?: string[]
}

// Collection Types (for future implementation)
export interface Collection {
  id: string
  name: string
  description?: string
  papers: Paper[]
  created_at: string
  updated_at: string
}
