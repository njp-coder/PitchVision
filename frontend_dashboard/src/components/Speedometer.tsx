interface Props {
  releaseKmh: number
  postBounceKmh: number
  reductionPct: number
}

export function Speedometer({ releaseKmh, postBounceKmh, reductionPct }: Props) {
  return (
    <div className="flex gap-4">
      <SpeedCard label="Release Speed" value={releaseKmh} color="text-yellow-400" />
      <SpeedCard label="Post-Bounce" value={postBounceKmh} color="text-orange-400" />
      <div className="flex flex-col items-center justify-center bg-gray-800 rounded-xl px-4 py-3 min-w-[90px]">
        <span className="text-xs text-gray-400">Drop</span>
        <span className="text-xl font-bold text-red-400">{reductionPct.toFixed(0)}%</span>
      </div>
    </div>
  )
}

function SpeedCard({ label, value, color }: { label: string; value: number; color: string }) {
  return (
    <div className="flex flex-col items-center bg-gray-800 rounded-xl px-5 py-3 min-w-[100px]">
      <span className="text-xs text-gray-400">{label}</span>
      <span className={`text-3xl font-bold font-mono ${color}`}>{value.toFixed(0)}</span>
      <span className="text-xs text-gray-500">km/h</span>
    </div>
  )
}
