import { create } from 'zustand'
import type { JobResponse, SessionAnalytics, TrajectoryResult } from '../types/api'

interface AnalysisState {
  job: JobResponse | null
  deliveries: TrajectoryResult[]
  analytics: SessionAnalytics | null
  pitchMapB64: string
  liveFrameId: number
  serverVideoPath: string       // absolute path on server (for deriving URLs)
  annotatedVideoUrl: string     // served URL of the annotated output
  setJob: (job: JobResponse) => void
  addDelivery: (d: TrajectoryResult) => void
  setAnalytics: (a: SessionAnalytics) => void
  setPitchMap: (b64: string) => void
  setLiveFrameId: (id: number) => void
  setServerVideoPath: (p: string) => void
  setAnnotatedVideoUrl: (url: string) => void
  reset: () => void
}

export const useAnalysisStore = create<AnalysisState>((set) => ({
  job: null,
  deliveries: [],
  analytics: null,
  pitchMapB64: '',
  liveFrameId: 0,
  serverVideoPath: '',
  annotatedVideoUrl: '',
  setJob: (job) => set({ job }),
  addDelivery: (d) => set((s) => ({ deliveries: [...s.deliveries, d] })),
  setAnalytics: (analytics) => set({ analytics }),
  setPitchMap: (pitchMapB64) => set({ pitchMapB64 }),
  setLiveFrameId: (liveFrameId) => set({ liveFrameId }),
  setServerVideoPath: (serverVideoPath) => set({ serverVideoPath }),
  setAnnotatedVideoUrl: (annotatedVideoUrl) => set({ annotatedVideoUrl }),
  reset: () =>
    set({
      job: null, deliveries: [], analytics: null, pitchMapB64: '',
      liveFrameId: 0, serverVideoPath: '', annotatedVideoUrl: '',
    }),
}))
