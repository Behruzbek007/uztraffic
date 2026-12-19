import { cn } from '@/lib/utils'
import { useSnapshot } from './useSnapshot'

/* Faqat ishlab chiqishda (npm run dev) ko‘rinadi: ulanish holati va serverdagi mashinalar soni.
   Prod’da yo‘q — xaritadagi mashinalarni brauzer o‘zi simulyatsiya qiladi, ikki xil son chalg‘itardi. */
export function SnapshotDebug() {
  const { snapshot, status } = useSnapshot()
  return (
    <span data-testid="snapshot-debug" className="ml-2 flex items-center gap-1.5 tabular-nums">
      <span
        className={cn(
          'size-1.5 rounded-full',
          status === 'live' ? 'bg-signal-green' : status === 'offline' ? 'bg-signal-red' : 'bg-signal-amber',
        )}
      />
      {status} · {snapshot ? `${snapshot.stats.vehicles} mashina · ${snapshot.t.slice(11, 19)}` : '—'}
    </span>
  )
}
