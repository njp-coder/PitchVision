import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { getAnalytics, getPitchMap, getTrajectory } from '../api/jobs'
import { PitchMap } from '../components/PitchMap'
import { StatsPanel } from '../components/StatsPanel'
import { Speedometer } from '../components/Speedometer'
import { useAnalysisStore } from '../store/analysisStore'
import type { SessionAnalytics, TrajectoryResult } from '../types/api'

export function ReportPage() {
  const { jobId } = useParams<{ jobId: string }>()
  const { annotatedVideoUrl, serverVideoPath } = useAnalysisStore()

  const [analytics, setAnalytics] = useState<SessionAnalytics | null>(null)
  const [deliveries, setDeliveries] = useState<TrajectoryResult[]>([])
  const [pitchMapB64, setPitchMapB64] = useState('')
  const [zoneDistribution, setZoneDistribution] = useState<Record<string, number>>({})
  const [loading, setLoading] = useState(true)

  // Always load fresh from API — don't rely on WS store state
  useEffect(() => {
    if (!jobId) return
    async function load() {
      try {
        const [analyticsData, pitchData, trajectoryData] = await Promise.all([
          getAnalytics(jobId!),
          getPitchMap(jobId!),
          getTrajectory(jobId!),
        ])
        setAnalytics(analyticsData)
        setPitchMapB64(pitchData.heatmap_png_b64)
        setZoneDistribution(pitchData.zone_distribution)
        setDeliveries(trajectoryData)
      } catch (e) {
        console.error('Failed to load report:', e)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [jobId])

  // Derive annotated video URL from server path if not in store
  const videoUrl = annotatedVideoUrl || (() => {
    if (!serverVideoPath) return ''
    const filename = serverVideoPath.split('/').pop() ?? ''
    const stem = filename.replace(/\.[^.]+$/, '')
    return `/output/annotated_${stem}.mp4`
  })()

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center text-white">
        <p className="animate-pulse">Loading report...</p>
      </div>
    )
  }

  if (!analytics) {
    return (
      <div className="min-h-screen bg-gray-900 flex items-center justify-center text-white">
        <p>No report data. <Link to="/" className="text-yellow-400 underline">Start a new analysis</Link></p>
      </div>
    )
  }

  const avgSpeed = analytics.speed_stats

  return (
    <div className="min-h-screen bg-gray-900 text-white p-8 max-w-4xl mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-3xl font-bold">Session Report</h1>
        <Link to="/" className="text-sm text-yellow-400 hover:underline">+ New Analysis</Link>
      </div>

      <div className="mb-6">
        <StatsPanel analytics={analytics} />
      </div>

      {/* Annotated video */}
      {videoUrl && (
        <section className="bg-gray-800 rounded-2xl p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">Annotated Video</h2>
          <video
            src={videoUrl}
            controls
            className="rounded-lg w-full"
            style={{ maxHeight: 480 }}
          />
        </section>
      )}

      {/* Pitch map */}
      <section className="bg-gray-800 rounded-2xl p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">Pitch Map</h2>
        <PitchMap
          heatmapB64={pitchMapB64}
          zoneDistribution={zoneDistribution}
        />
      </section>

      {/* Speed */}
      <section className="bg-gray-800 rounded-2xl p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">Speed Summary</h2>
        <Speedometer
          releaseKmh={avgSpeed.avg_kmh}
          postBounceKmh={avgSpeed.min_kmh}
          reductionPct={avgSpeed.max_kmh > 0
            ? ((avgSpeed.max_kmh - avgSpeed.min_kmh) / avgSpeed.max_kmh) * 100
            : 0}
        />
      </section>

      {/* Deliveries table */}
      <section className="bg-gray-800 rounded-2xl p-6">
        <h2 className="text-lg font-semibold mb-4">Deliveries ({deliveries.length})</h2>
        {deliveries.length === 0 ? (
          <p className="text-gray-500 text-sm">No deliveries tracked — try fine-tuning the model on cricket data.</p>
        ) : (
          <div className="space-y-2 max-h-64 overflow-y-auto">
            {deliveries.map((d, i) => (
              <div key={d.track_id}
                className="flex items-center justify-between text-sm bg-gray-700 rounded-lg px-4 py-2">
                <span className="text-gray-300 w-6">#{i + 1}</span>
                <span className="text-gray-400">{d.points.length} pts</span>
                <span className="text-yellow-400 w-20 text-right">
                  {d.speed?.release_speed_kmh.toFixed(0) ?? '—'} km/h
                </span>
                <span className="text-orange-400 w-20 text-right">
                  {d.bounce ? `${d.bounce.world_y.toFixed(1)}m` : 'no bounce'}
                </span>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
