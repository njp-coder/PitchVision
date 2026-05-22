import { useEffect, useRef } from 'react'
import type { TrajectoryResult } from '../types/api'

interface Props {
  trajectories: TrajectoryResult[]
  currentFrameId: number
  width: number
  height: number
}

const TRAIL_COLOR = '#facc15'   // yellow-400
const BOUNCE_COLOR = '#f97316'  // orange-500
const RELEASE_COLOR = '#22c55e' // green-500
const TRAIL_LENGTH = 30

export function TrajectoryCanvas({ trajectories, currentFrameId, width, height }: Props) {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    ctx.clearRect(0, 0, width, height)

    for (const traj of trajectories) {
      const visible = traj.points.filter(
        (p) => p.frame_id <= currentFrameId && p.frame_id >= currentFrameId - TRAIL_LENGTH,
      )
      if (visible.length < 2) continue

      // Fading trail
      for (let i = 1; i < visible.length; i++) {
        const alpha = i / visible.length
        ctx.beginPath()
        ctx.strokeStyle = TRAIL_COLOR
        ctx.globalAlpha = alpha * 0.9
        ctx.lineWidth = 2.5
        ctx.moveTo(visible[i - 1].pixel_x, visible[i - 1].pixel_y)
        ctx.lineTo(visible[i].pixel_x, visible[i].pixel_y)
        ctx.stroke()
      }

      // Current position dot
      ctx.globalAlpha = 1
      const last = visible[visible.length - 1]
      ctx.beginPath()
      ctx.arc(last.pixel_x, last.pixel_y, 6, 0, Math.PI * 2)
      ctx.fillStyle = TRAIL_COLOR
      ctx.fill()

      // Bounce marker
      if (traj.bounce && traj.bounce.frame_id <= currentFrameId) {
        const bx = traj.bounce.pixel_x
        const by = traj.bounce.pixel_y
        ctx.strokeStyle = BOUNCE_COLOR
        ctx.lineWidth = 2.5
        const s = 8
        ctx.beginPath()
        ctx.moveTo(bx - s, by - s); ctx.lineTo(bx + s, by + s)
        ctx.moveTo(bx + s, by - s); ctx.lineTo(bx - s, by + s)
        ctx.stroke()
      }

      // Release point
      if (traj.release_pixel) {
        ctx.beginPath()
        ctx.arc(traj.release_pixel[0], traj.release_pixel[1], 5, 0, Math.PI * 2)
        ctx.fillStyle = RELEASE_COLOR
        ctx.fill()
      }

      // Speed label
      if (traj.speed?.release_speed_kmh) {
        ctx.fillStyle = '#ffffff'
        ctx.font = '13px monospace'
        ctx.fillText(`${traj.speed.release_speed_kmh.toFixed(0)} km/h`, last.pixel_x + 10, last.pixel_y - 8)
      }
    }

    ctx.globalAlpha = 1
  }, [trajectories, currentFrameId, width, height])

  return (
    <canvas
      ref={canvasRef}
      width={width}
      height={height}
      className="absolute inset-0 pointer-events-none"
    />
  )
}
