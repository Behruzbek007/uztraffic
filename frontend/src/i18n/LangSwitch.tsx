import { cn } from '@/lib/utils'
import { LANGS, useI18n } from './context'

/* Landing navbar uchun ixcham “UZ | EN” almashtirgich. `tone` — navbar matni rangi
   (HoverLinks bilan bir xil: shaffof panelda oq, kapsulada to‘q). Ikki holatli tugma emas,
   ikkita aniq tanlov: hozirgi til pill bilan ajratiladi. */
export function LangSwitch({ tone, className }: { tone: 'light' | 'dark'; className?: string }) {
  const { lang, setLang, t } = useI18n()
  return (
    <div role="group" aria-label={t.lang.label} className={cn('inline-flex h-9 items-center rounded-full p-0.5 text-[12px] font-semibold', className)}>
      {LANGS.map((l) => {
        const on = l === lang
        return (
          <button
            key={l}
            type="button"
            lang={l}
            aria-pressed={on}
            aria-label={t.lang[l]}
            onClick={() => setLang(l)}
            className={cn(
              'h-8 rounded-full px-2.5 uppercase tracking-[0.04em] transition-[background-color,opacity] duration-200',
              on
                ? tone === 'dark'
                  ? 'bg-ink/[0.06] opacity-100'
                  : 'bg-white/22 opacity-100 ring-1 ring-inset ring-white/25'
                : 'opacity-60 hover:opacity-100',
            )}
          >
            {l}
          </button>
        )
      })}
    </div>
  )
}
