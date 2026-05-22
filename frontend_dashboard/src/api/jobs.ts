import type { JobResponse, SessionAnalytics, TrajectoryResult } from '../types/api'
import client from './client'

export async function createJob(videoPath: string, fpsOverride?: number): Promise<JobResponse> {
  const { data } = await client.post<JobResponse>('/jobs', {
    video_path: videoPath,
    fps_override: fpsOverride ?? null,
  })
  return data
}

export async function getJob(jobId: string): Promise<JobResponse> {
  const { data } = await client.get<JobResponse>(`/jobs/${jobId}`)
  return data
}

export async function getTrajectory(jobId: string): Promise<TrajectoryResult[]> {
  const { data } = await client.get<{ deliveries: TrajectoryResult[] }>(`/jobs/${jobId}/trajectory`)
  return data.deliveries
}

export async function getPitchMap(jobId: string): Promise<{ heatmap_png_b64: string; zone_distribution: Record<string, number>; speed_stats: Record<string, number> }> {
  const { data } = await client.get(`/jobs/${jobId}/pitch-map`)
  return data
}

export async function getAnalytics(jobId: string): Promise<SessionAnalytics> {
  const { data } = await client.get<{ analytics: SessionAnalytics }>(`/jobs/${jobId}/analytics`)
  return data.analytics
}
