interface Props {
  heatmapB64: string
  zoneDistribution: Record<string, number>
}

const ZONE_LABELS: Record<string, string> = {
  yorker: 'Yorker',
  full: 'Full',
  good_length: 'Good Length',
  back_of_length: 'Back of Length',
  short: 'Short',
  bouncer: 'Bouncer',
  unknown: 'Other',
}

export function PitchMap({ heatmapB64, zoneDistribution }: Props) {
  const total = Object.values(zoneDistribution).reduce((s, v) => s + v, 0) || 1

  return (
    <div className="flex gap-6 items-start">
      {heatmapB64 && (
        <img
          src={`data:image/png;base64,${heatmapB64}`}
          alt="Pitch heatmap"
          className="rounded-lg border border-gray-700"
          style={{ height: 280 }}
        />
      )}
      <div className="flex flex-col gap-2 flex-1">
        <p className="text-sm font-semibold text-gray-300 mb-1">Zone Distribution</p>
        {Object.entries(ZONE_LABELS).map(([key, label]) => {
          const count = zoneDistribution[key] ?? 0
          const pct = Math.round((count / total) * 100)
          return (
            <div key={key}>
              <div className="flex justify-between text-xs text-gray-400 mb-0.5">
                <span>{label}</span>
                <span>{count} ({pct}%)</span>
              </div>
              <div className="h-1.5 bg-gray-700 rounded-full overflow-hidden">
                <div
                  className="h-full bg-yellow-400 rounded-full transition-all duration-500"
                  style={{ width: `${pct}%` }}
                />
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
