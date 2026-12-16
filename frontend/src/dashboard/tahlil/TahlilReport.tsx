import { Icon } from '@iconify/react'
import { cn } from '@/lib/utils'
import { useTone } from '../chorrahalar/shared'
import { DivergingBars, Legend, LineChart, type Series } from './charts'
import type { Comparison } from './useComparison'
import { useT } from '@/i18n/context'

const COLORS = {
  ai: { light: '#d9714a', dark: '#d9714a' },
  fixed: { light: '#2a78d6', dark: '#3987e5' },
} as const

const round1 = (v: number) => Math.round(v * 10) / 10
const clock = (ms: number) => {
  const d = new Date(ms)
  return [d.getHours(), d.getMinutes(), d.getSeconds()].map((n) => String(n).padStart(2, '0')).join(':')
}

/* AI tahlil — hisobot: “AI foyda beryaptimi?” degan savolga bitta sahifada javob —
   ko‘rsatkichlar, vaqt bo‘yicha kutish va chorrahalar kesimidagi farq. Hammasi serverdagi
   simulyatsiyadan; fiks taymer yutgan joylar ham yashirilmaydi. */
export function TahlilReport({ data, offline }: { data: Comparison | null; offline: boolean }) {
  const t = useTone()
  const tr = useT()
  const a = tr.analytics
  const series: Series[] = [
    { key: 'ai', label: tr.mode.ai, color: t.dark ? COLORS.ai.dark : COLORS.ai.light },
    { key: 'fixed', label: tr.mode.fixed, color: t.dark ? COLORS.fixed.dark : COLORS.fixed.light },
  ]

  if (!data) {
    return (
      <div className={cn('grid min-h-[40svh] place-items-center rounded-[24px] p-8 text-center', t.card)} role="status">
        <div className="max-w-[46ch]">
          <Icon icon={offline ? 'tabler:plug-connected-x' : 'tabler:loader-2'} className={cn('mx-auto size-7', t.muted, !offline && 'motion-safe:animate-spin')} />
          <p className="mt-3 text-[15px] font-semibold">{offline ? a.offlineTitle : a.loading}</p>
          {offline && <p className={cn('mt-1 text-[13px]', t.muted)}>{a.offlineDesc}</p>}
        </div>
      </div>
    )
  }

  const { ai, fixed } = data
  const diff = ai !== null && fixed !== null ? round1(ai - fixed) : null
  const percent = diff !== null && fixed ? Math.round((Math.abs(diff) / fixed) * 100) : 0
  const spots = data.intersections
    .flatMap((r) => (r.ai !== null && r.fixed !== null ? [{ ...r, ai: r.ai, fixed: r.fixed, diff: round1(r.ai - r.fixed) }] : []))
    .sort((x, y) => x.diff - y.diff)
  const wins = spots.filter((r) => r.diff < 0).length
  const rows = data.points.map((p) => ({ at: Date.parse(p.t), ai: p.ai, fixed: p.fixed }))
  const seconds = (v: number | null) => (v === null ? '—' : `${v.toFixed(1)} s`)

  const kpis = [
    { label: a.aiAvg, value: seconds(ai), dot: series[0].color },
    { label: a.fixedAvg, value: seconds(fixed), dot: series[1].color },
    {
      label: a.diff,
      value: diff === null ? '—' : `${diff > 0 ? '+' : diff < 0 ? '−' : ''}${Math.abs(diff).toFixed(1)} s`,
      icon: diff !== null && diff > 0 ? 'tabler:trending-up' : 'tabler:trending-down',
      hint: !diff ? undefined : `${diff < 0 ? a.aiFaster : a.fixedFaster} · ${percent}%`,
    },
    { label: a.wins, value: spots.length ? `${wins} / ${spots.length}` : '—', icon: 'tabler:traffic-lights' },
  ]

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-3 xl:grid-cols-4">
        {kpis.map((k) => (
          <div key={k.label} className={cn('rounded-[22px] p-4', t.card)}>
            <p className={cn('flex items-center gap-1.5 text-[12.5px]', t.muted)}>
              {k.dot && <span className="size-2 rounded-full" style={{ background: k.dot }} />}
              {k.icon && <Icon icon={k.icon} className="size-4" />}
              {k.label}
            </p>
            <p className="mt-2 font-display text-[30px] font-bold leading-none tabular-nums tracking-[-0.03em]">{k.value}</p>
            {k.hint && <p className={cn('mt-1.5 text-[12px]', t.muted)}>{k.hint}</p>}
          </div>
        ))}
      </div>

      <section className={cn('rounded-[24px] p-5', t.card)}>
        <div className="mb-3 flex flex-wrap items-baseline justify-between gap-2">
          <div>
            <h2 className="text-[15px] font-semibold">{a.timelineTitle}</h2>
            <p className={cn('mt-0.5 text-[12.5px]', t.muted)}>{a.timelineDesc(Math.round(data.window / 60))}</p>
          </div>
          <Legend series={series} />
        </div>
        {rows.length > 1 ? (
          <LineChart rows={rows} x="at" series={series} xLabel={clock} unit="s" />
        ) : (
          <p className={cn('grid h-[220px] place-items-center text-[13px]', t.muted)}>{a.collecting}</p>
        )}
      </section>

      <section className={cn('rounded-[24px] p-5', t.card)}>
        <div className="mb-3">
          <h2 className="text-[15px] font-semibold">{a.bySpotTitle}</h2>
          <p className={cn('mt-0.5 text-[12.5px]', t.muted)}>{a.bySpotDesc}</p>
        </div>
        {spots.length > 0 ? (
          <DivergingBars
            rows={spots.map((r) => ({ label: r.name, value: r.diff, detail: a.detail(r.ai, r.fixed) }))}
            neg={series[0]}
            pos={series[1]}
            unit="s"
          />
        ) : (
          <p className={cn('grid h-[120px] place-items-center text-[13px]', t.muted)}>{a.collecting}</p>
        )}
      </section>
    </div>
  )
}
