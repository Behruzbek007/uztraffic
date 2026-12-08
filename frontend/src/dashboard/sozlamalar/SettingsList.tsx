import { useState, type ReactNode } from 'react'
import { motion } from 'motion/react'
import { Icon } from '@iconify/react'
import { spring } from '@/lib/motion'
import { cn } from '@/lib/utils'
import { useTone } from '../chorrahalar/shared'
import { Group, Row } from './controls'
import { DataRows, DensityRow, LanguageRow, MapStyleChoices, MapToggles, MotionRow, ResetRow, SECTIONS, ShortcutRows, ThemeChoices, useSettings, type SectionId, type SettingsModel } from './sections'
import { useT } from '@/i18n/context'

/* bo‘lim mazmuni */
function body(id: SectionId, s: SettingsModel, t: ReturnType<typeof useT>): ReactNode {
  switch (id) {
    case 'korinish':
      return (
        <>
          <Row stack title={t.settings.theme.title} desc={t.settings.theme.desc}>
            <ThemeChoices s={s} />
          </Row>
          <MotionRow s={s} />
          <LanguageRow />
        </>
      )
    case 'xarita':
      return (
        <>
          <Row stack title={t.settings.mapStyle.title} desc={t.settings.mapStyle.desc}>
            <MapStyleChoices s={s} />
          </Row>
          <MapToggles s={s} />
          <DensityRow s={s} />
        </>
      )
    case 'klaviatura':
      return <ShortcutRows />
    case 'malumot':
      return <DataRows s={s} />
    case 'tiklash':
      return <ResetRow />
  }
}

/* Sozlamalar (macOS “Tizim sozlamalari” uslubi): chapda bo‘limlar, o‘ngda tanlangani */
export function SettingsList() {
  const t = useTone()
  const tr = useT()
  const s = useSettings()
  const [id, setId] = useState<SectionId>('korinish')
  const sec = tr.settings.sections[id]
  const secIcon = SECTIONS.find((x) => x.id === id)!.icon
  return (
    <div className="grid gap-4 lg:grid-cols-[240px_minmax(0,760px)]">
      <nav aria-label={tr.settings.sectionsAria} className={cn('h-fit rounded-[24px] p-2 lg:sticky lg:top-3', t.card)}>
        {SECTIONS.map((x) => {
          const on = x.id === id
          return (
            <button key={x.id} onClick={() => setId(x.id)} aria-current={on} className={cn('relative flex w-full items-center gap-3 rounded-2xl px-3 py-2.5 text-left', !on && t.hover)}>
              {on && <motion.span layoutId="settings-nav" transition={spring} className={cn('absolute inset-0 rounded-2xl', t.active)} />}
              <Icon icon={x.icon} className="relative size-[18px] shrink-0" />
              <span className="relative min-w-0">
                <span className="block text-[13.5px] font-medium">{tr.settings.sections[x.id].title}</span>
                <span className={cn('block truncate text-[12px]', t.muted)}>{tr.settings.sections[x.id].desc}</span>
              </span>
            </button>
          )
        })}
      </nav>
      {/* chiqish animatsiyasisiz: ichidagi layoutId’li boshqaruvlar bilan “wait” rejimi osilib qoladi */}
      <motion.div key={id} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} transition={{ type: 'spring', bounce: 0, duration: 0.3 }}>
        <Group title={sec.title} icon={secIcon} desc={sec.desc}>
          {body(id, s, tr)}
        </Group>
      </motion.div>
    </div>
  )
}
