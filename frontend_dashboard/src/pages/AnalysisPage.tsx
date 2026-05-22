import { useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useAnalysisWebSocket } from '../api/websocket'
import { getJob, getPitchMap } from '../api/jobs'
import { TrajectoryCanvas } from '../components/TrajectoryCanvas'
import { Speedometer } from '../components/Speedometer'
import { useAnalysisStore } from '../store/analysisStore'
import type { WsMessage } from '../types/api'

/** Convert a server absolute path like /abs/path/output/uploads/foo.mp4
 *  to a browser-accessible URL like /output/uploads/foo.mp4 */
function serverPathToUrl(serverPath: string): string {
  const marker = '/output/'
  const idx = serverPath.indexOf(marker)
  return idx >= 0 ? serverPath.slice(idx) : ''
}

/** Derive the annotated video URL from the original upload path */
function annotatedUrl(serverPath: string): string {
  const filename = serverPath.split('/').pop() ?? ''
  const stem = filename.replace(/\.[^.]+$/, '')
  return `/output/annotated_${stem}.mp4`
}

export function AnalysisPage() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const [videoSize, setVideoSize] = useState({ width: 640, height: 360 })
  const videoRef = useRef<HTMLVideoElement>(null)

  const {
    job, deliveries, setJob, addDelivery, setAnalytics, setPitchMap,
    setLiveFrameId, liveFrameId, serverVideoPath, setAnnotatedVideoUrl, annotatedVideoUrl,
  } = useAnalysisStore()

  const uploadedVideoUrl = serverVideoPath ? serverPathToUrl(serverVideoPath) : ''

  // Poll job status
  useEffect(() => {
    if (!jobId) return
    const interval = setInterval(async () => {
      const j = await getJob(jobId)
      setJob(j)
      if (j.status === 'complete') {
        clearInterval(interval)
        const pm = await getPitchMap(jobId)
        setPitchMap(pm.heatmap_png_b64)
        const url = annotatedUrl(serverVideoPath)
        setAnnotatedVideoUrl(url)
      }
    }, 1500)
    return () => clearInterval(interval)
  }, [jobId, setJob, setPitchMap, serverVideoPath, setAnnotatedVideoUrl])

  const handleWsMessage = useCallback(
    (msg: WsMessage) => {
      if (msg.type === 'frame') setLiveFrameId(msg.frame_id)
      if (msg.type === 'delivery_complete') addDelivery(msg.delivery)
      if (msg.type === 'job_complete') {
        setAnalytics(msg.summary)
        navigate(`/report/${jobId}`)
      }
    },
    [jobId, addDelivery, setAnalytics, setLiveFrameId, navigate],
  )

  useAnalysisWebSocket(jobId ?? null, handleWsMessage)

  // Switch video src to annotated output once ready
  useEffect(() => {
    if (annotatedVideoUrl && videoRef.current) {
      videoRef.current.src = annotatedVideoUrl
      videoRef.current.load()
    }
  }, [annotatedVideoUrl])

  const latestDelivery = deliveries[deliveries.length - 1]
  const latestSpeed = latestDelivery?.speed
  const isComplete = job?.status === 'complete'

  return (
    <div className="min-h-screen bg-gray-900 text-white p-6">
      <h1 className="text-2xl font-bold mb-1">
        {isComplete ? 'Analysis Complete' : 'Analysing...'}
      </h1>
      <p className="text-gray-400 text-sm mb-4">Job: {jobId}</p>

      {/* Progress bar */}
      <div className="h-1.5 bg-gray-700 rounded-full mb-6">
        <div
          className="h-full bg-yellow-400 rounded-full transition-all duration-300"
          style={{ width: `${job?.progress_pct ?? 0}%` }}
        />
      </div>

      {/* Video + trajectory canvas overlay */}
      <div className="relative inline-block mb-6 bg-black rounded-lg overflow-hidden">
        <video
          ref={videoRef}
          src={uploadedVideoUrl || undefined}
          className="rounded-lg block"
          style={{ maxWidth: 720 }}
          controls
          onLoadedMetadata={(e) => {
            const v = e.currentTarget
            setVideoSize({ width: v.videoWidth, height: v.videoHeight })
          }}
        />
        {!isComplete && (
          <TrajectoryCanvas
            trajectories={deliveries}
            currentFrameId={liveFrameId}
            width={videoSize.width}
            height={videoSize.height}
          />
        )}
        {isComplete && annotatedVideoUrl && (
          <div className="absolute top-2 right-2 bg-yellow-400 text-black text-xs font-bold px-2 py-1 rounded">
            Annotated
          </div>
        )}
      </div>

      {/* Live speed */}
      {latestSpeed && (
        <div className="mb-6">
          <p className="text-xs text-gray-400 mb-2">Latest Delivery</p>
          <Speedometer
            releaseKmh={latestSpeed.release_speed_kmh}
            postBounceKmh={latestSpeed.post_bounce_speed_kmh}
            reductionPct={latestSpeed.speed_reduction_pct}
          />
        </div>
      )}

      <p className="text-gray-500 text-sm">
        {deliveries.length} deliveries tracked · Frame {liveFrameId}
      </p>
    </div>
  )
}
