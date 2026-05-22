import { useRef, useState } from 'react'
import { createJob } from '../api/jobs'
import { useAnalysisStore } from '../store/analysisStore'

async function uploadFileWithProgress(
  file: File,
  onProgress: (pct: number) => void,
): Promise<string> {
  return new Promise((resolve, reject) => {
    const form = new FormData()
    form.append('file', file)

    const xhr = new XMLHttpRequest()
    xhr.open('POST', '/api/v1/upload')

    xhr.upload.addEventListener('progress', (e) => {
      if (e.lengthComputable) onProgress(Math.round((e.loaded / e.total) * 100))
    })

    xhr.addEventListener('load', () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        const data = JSON.parse(xhr.responseText)
        resolve(data.server_path as string)
      } else {
        reject(new Error(`Upload failed: ${xhr.statusText}`))
      }
    })

    xhr.addEventListener('error', () => reject(new Error('Network error during upload')))
    xhr.send(form)
  })
}

function formatSize(bytes: number): string {
  if (bytes > 1e9) return `${(bytes / 1e9).toFixed(1)} GB`
  if (bytes > 1e6) return `${(bytes / 1e6).toFixed(0)} MB`
  return `${(bytes / 1e3).toFixed(0)} KB`
}

export function VideoUpload({ onJobStarted }: { onJobStarted: (jobId: string) => void }) {
  const fileRef = useRef<HTMLInputElement>(null)
  const [dragging, setDragging] = useState(false)
  const [uploadPct, setUploadPct] = useState<number | null>(null)
  const [phase, setPhase] = useState<'idle' | 'uploading' | 'submitting'>('idle')
  const [fileInfo, setFileInfo] = useState<{ name: string; size: number } | null>(null)
  const setJob = useAnalysisStore((s) => s.setJob)
  const setServerVideoPath = useAnalysisStore((s) => s.setServerVideoPath)

  async function submit(file: File) {
    setFileInfo({ name: file.name, size: file.size })
    try {
      setPhase('uploading')
      setUploadPct(0)
      const serverPath = await uploadFileWithProgress(file, setUploadPct)
      setServerVideoPath(serverPath)
      setPhase('submitting')
      const job = await createJob(serverPath)
      setJob(job)
      onJobStarted(job.job_id)
    } catch (err) {
      console.error(err)
      setPhase('idle')
      setUploadPct(null)
      setFileInfo(null)
      alert('Upload failed. Check the API server is running.')
    }
  }

  function onDrop(e: React.DragEvent) {
    e.preventDefault()
    setDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) submit(file)
  }

  const busy = phase !== 'idle'

  return (
    <div
      className={`border-2 border-dashed rounded-xl p-12 text-center transition-colors
        ${busy ? 'opacity-80 pointer-events-none' : 'cursor-pointer'}
        ${dragging ? 'border-yellow-400 bg-yellow-400/10' : 'border-gray-600 hover:border-gray-400'}`}
      onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
      onDragLeave={() => setDragging(false)}
      onDrop={onDrop}
      onClick={() => !busy && fileRef.current?.click()}
    >
      <input ref={fileRef} type="file" accept="video/*" className="hidden"
        onChange={(e) => { const f = e.target.files?.[0]; if (f) submit(f) }} />

      <div className="text-5xl mb-4">🏏</div>

      {!busy && (
        <>
          <p className="text-lg font-semibold text-white">Drop a cricket video here</p>
          <p className="text-sm text-gray-400 mt-1">MP4, MOV, AVI — any angle</p>
        </>
      )}

      {busy && fileInfo && (
        <p className="text-sm text-gray-300 mb-3 truncate">
          {fileInfo.name} <span className="text-gray-500">({formatSize(fileInfo.size)})</span>
        </p>
      )}

      {phase === 'uploading' && uploadPct !== null && (
        <div className="mt-4">
          <div className="flex justify-between text-xs text-gray-400 mb-1">
            <span>Uploading to server...</span>
            <span>{uploadPct}%</span>
          </div>
          <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
            <div
              className="h-full bg-yellow-400 rounded-full transition-all duration-200"
              style={{ width: `${uploadPct}%` }}
            />
          </div>
          {fileInfo && fileInfo.size > 200e6 && uploadPct < 5 && (
            <p className="text-xs text-gray-500 mt-2">
              Large file — upload may take a minute even on localhost
            </p>
          )}
        </div>
      )}

      {phase === 'submitting' && (
        <p className="text-yellow-400 mt-4 animate-pulse">Starting analysis job...</p>
      )}
    </div>
  )
}
