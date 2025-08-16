import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { Paper } from '@/types/api'

interface AppState {
  // UI State
  theme: 'light' | 'dark'
  sidebarCollapsed: boolean
  activePanel: 'summary' | 'dependencies' | 'chat' | 'notebook'
  
  // Current Context
  currentPaper: Paper | null
  currentChatSession: string | null
  
  // Paper Management
  savedPapers: Paper[]
  recentPapers: Paper[]
  
  // Actions
  setTheme: (theme: 'light' | 'dark') => void
  setSidebarCollapsed: (collapsed: boolean) => void
  setActivePanel: (panel: 'summary' | 'dependencies' | 'chat' | 'notebook') => void
  setCurrentPaper: (paper: Paper | null) => void
  addToRecent: (paper: Paper) => void
  savePaper: (paper: Paper) => void
  removeSavedPaper: (paperId: string) => void
}

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      // Initial state
      theme: 'light',
      sidebarCollapsed: false,
      activePanel: 'summary',
      currentPaper: null,
      currentChatSession: null,
      savedPapers: [],
      recentPapers: [],

      // Actions
      setTheme: (theme) => set({ theme }),
      setSidebarCollapsed: (collapsed) => set({ sidebarCollapsed: collapsed }),
      setActivePanel: (panel) => set({ activePanel: panel }),
      setCurrentPaper: (paper) => set({ currentPaper: paper }),
      
      addToRecent: (paper) => set((state) => ({
        recentPapers: [
          paper,
          ...state.recentPapers.filter(p => p.id !== paper.id).slice(0, 9)
        ]
      })),
      
      savePaper: (paper) => set((state) => ({
        savedPapers: state.savedPapers.find(p => p.id === paper.id)
          ? state.savedPapers
          : [...state.savedPapers, paper]
      })),
      
      removeSavedPaper: (paperId) => set((state) => ({
        savedPapers: state.savedPapers.filter(p => p.id !== paperId)
      }))
    }),
    {
      name: 'paper-ide-store',
      partialize: (state) => ({
        theme: state.theme,
        sidebarCollapsed: state.sidebarCollapsed,
        savedPapers: state.savedPapers,
        recentPapers: state.recentPapers
      })
    }
  )
)
