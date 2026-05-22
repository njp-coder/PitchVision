import type { SessionAnalytics } from '../types/api'

export function StatsPanel({ analytics }: { analytics: SessionAnalytics }) {
  const { speed_stats, total_deliveries } = analytics

  const stats = [
    { label: 'Deliveries', value: total_deliveries, unit: '' },
    { label: 'Avg Speed', value: speed_stats.avg_kmh.toFixed(1), unit: 'km/h' },
    { label: 'Max Speed', value: speed_stats.max_kmh.toFixed(1), unit: 'km/h' },
    { label: 'Min Speed', value: speed_stats.min_kmh.toFixed(1), unit: 'km/h' },
  ]

  return (
    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
      {stats.map(({ label, value, unit }) => (
        <div key={label} className="bg-gray-800 rounded-xl p-4 text-center">
          <p className="text-xs text-gray-400">{label}</p>
          <p className="text-2xl font-bold text-white font-mono">{value}</p>
          {unit && <p className="text-xs text-gray-500">{unit}</p>}
        </div>
      ))}
    </div>
  )
}
