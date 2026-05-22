export interface BoundingBox {
  x1: number
  y1: number
  x2: number
  y2: number
  confidence: number
  center: [number, number]
  area: number
}

export interface BallDetection {
  frame_id: number
  timestamp_ms: number
  track_id: number
  bbox: BoundingBox
  is_confirmed: boolean
  center_x: number
  center_y: number
}

export interface TrajectoryPoint {
  frame_id: number
  timestamp_ms: number
  pixel_x: number
  pixel_y: number
  world_x: number
  world_y: number
  world_z: number
}

export interface BounceEvent {
  frame_id: number
  timestamp_ms: number
  world_x: number
  world_y: number
  pixel_x: number
  pixel_y: number
}

export interface SpeedEstimate {
  release_speed_kmh: number
  post_bounce_speed_kmh: number
  speed_reduction_pct: number
}

export interface TrajectoryResult {
  track_id: number
  points: TrajectoryPoint[]
  bounce: BounceEvent | null
  speed: SpeedEstimate | null
  release_pixel: [number, number] | null
  frame_start: number
  frame_end: number
}

export interface ZoneDistribution {
  yorker: number
  full: number
  good_length: number
  back_of_length: number
  short: number
  bouncer: number
  unknown: number
}

export interface SpeedStats {
  min_kmh: number
  max_kmh: number
  avg_kmh: number
  median_kmh: number
}

export interface SessionAnalytics {
  total_deliveries: number
  zone_distribution: ZoneDistribution
  speed_stats: SpeedStats
}

export interface JobResponse {
  job_id: string
  status: 'queued' | 'processing' | 'complete' | 'failed'
  progress_pct: number
  error: string | null
}

// WebSocket message types
export type WsMessage =
  | { type: 'frame'; frame_id: number; detections: BallDetection[] }
  | { type: 'delivery_complete'; delivery: TrajectoryResult }
  | { type: 'job_complete'; summary: SessionAnalytics }
