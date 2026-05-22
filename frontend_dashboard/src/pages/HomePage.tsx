import { useNavigate } from 'react-router-dom'
import { VideoUpload } from '../components/VideoUpload'
import { useAnalysisStore } from '../store/analysisStore'

export function HomePage() {
  const navigate = useNavigate()
  const reset = useAnalysisStore((s) => s.reset)

  function handleJobStarted(jobId: string) {
    navigate(`/analysis/${jobId}`)
  }

  return (
    <div className="min-h-screen bg-gray-900 flex flex-col items-center justify-center p-8">
      <h1 className="text-4xl font-bold text-white mb-2">PitchVision</h1>
      <p className="text-gray-400 mb-10 text-center max-w-md">
        Cricket ball tracking &amp; analytics. Upload a video to get trajectory, speed, and pitch map instantly.
      </p>
      <div className="w-full max-w-lg">
        <VideoUpload onJobStarted={handleJobStarted} />
      </div>
    </div>
  )
}
