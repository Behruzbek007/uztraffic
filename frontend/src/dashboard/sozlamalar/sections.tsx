import { useEffect, useState } from 'react'
import { Icon } from '@iconify/react'
import { cn } from '@/lib/utils'
import { useTone } from '../chorrahalar/shared'
import { useTheme, type ThemePref } from '../theme'
import { useMapSettings } from '../xarita/useMapSettings'
import { DENSITY, STYLE_OPTIONS } from '../xarita/mapSettings'
import { loadIndex, type CityIndex } from '../xarita/roads'
import { Choice, Kbd, Row, Segmented, Slider, ThemePreview, Toggle } from './controls'
import { LANGS, useI18n, useT } from '@/i18n/context'

/* Sozlamalar modeli: bir joyda — har variant shu bitta holatni turlicha joylashtiradi.
   Har sozlama haqiqatan ishlaydi: mavzu va harakat — butun dashboard’ga, xarita — Jonli xarita sahifasiga. */
export function useSettings() {
  const theme = useTheme()
  const [map, setMap] = useMapSettings()
  const [city, setCity] = useState<CityIndex | null>(null)
  useEffect(() => {
    loadIndex()
      .then(setCity)
      .catch(() => setCity(null))
  }, [])
  return { theme, map, setMap, city }
}
export type SettingsModel = ReturnType<typeof useSettings>

// sarlavha va izoh — i18n’dagi settings.sections[id]
export const SECTIONS = [
  { id: 'korinish', icon: 'tabler:palette' },
  { id: 'xarita', icon: 'tabler:map-2' },
  { id: 'klaviatura', icon: 'tabler:keyboard' },
  { id: 'malumot', icon: 'tabler:database' },
  { id: 'tiklash', icon: 'tabler:restore' },
] as const
export type SectionId = (typeof SECTIONS)[number]['id']

const THEMES: ThemePref[] = ['light', 'dark', 'system']

export function ThemeChoices({ s, layoutId = 'theme-dot' }: { s: SettingsModel; layoutId?: string }) {
  const t = useT().settings
  return (
    <div role="radiogroup" aria-label={t.theme.title} className="grid grid-cols-3 gap-2">
      {THEMES.map((id) => (
        <Choice key={id} on={s.theme.pref === id} onClick={() => s.theme.setPref(id)} label={t.themes[id].label} hint={t.themes[id].hint} layoutId={layoutId}>
          {id === 'system' ? (
            <span className="absolute inset-0 flex">
              <span className="relative w-1/2 overflow-hidden">
                <span className="absolute inset-y-0 left-0 w-[200%]">
                  <ThemePreview tone="light" />
                </span>
              </span>
              <span className="relative w-1/2 overflow-hidden">
                <span className="absolute inset-y-0 right-0 w-[200%]">
                  <ThemePreview tone="dark" />
                </span>
              </span>
            </span>
          ) : (
            <ThemePreview tone={id} />
          )}
        </Choice>
      ))}
    </div>
  )
}

export function MotionRow({ s }: { s: SettingsModel }) {
  const t = useT().settings.motion
  return (
    <Row title={t.title} desc={t.desc}>
      <Segmented
        id="motion"
        label={t.title}
        value={s.theme.motion}
        onChange={s.theme.setMotion}
        options={[
          { id: 'system', label: t.system },
          { id: 'reduce', label: t.reduce },
        ]}
      />
    </Row>
  )
}

export function MapStyleChoices({ s, layoutId = 'map-style-dot' }: { s: SettingsModel; layoutId?: string }) {
  const t = useT()
  return (
    <div role="radiogroup" aria-label={t.settings.mapStyle.aria} className="grid grid-cols-3 gap-2">
      {STYLE_OPTIONS.map((o) => (
        <Choice key={o.id} on={s.map.style === o.id} onClick={() => s.setMap({ style: o.id })} label={t.map.styles[o.id]} layoutId={layoutId}>
          <span className="absolute inset-0" style={{ background: o.swatch }} />
        </Choice>
      ))}
    </div>
  )
}

export function MapToggles({ s }: { s: SettingsModel }) {
  const t = useT().map.toggles
  return (
    <>
      <Row title={t.labels.title} desc={t.labels.desc}>
        <Toggle label={t.labels.title} checked={s.map.labels} onChange={(v) => s.setMap({ labels: v })} />
      </Row>
      <Row title={t.lanes.title} desc={t.lanes.desc}>
        <Toggle label={t.lanes.title} checked={s.map.lanes} onChange={(v) => s.setMap({ lanes: v })} />
      </Row>
      <Row title={t.cars.title} desc={t.cars.desc}>
        <Toggle label={t.cars.title} checked={s.map.cars} onChange={(v) => s.setMap({ cars: v })} />
      </Row>
      <Row title={t.traffic.title} desc={t.traffic.desc}>
        <Toggle label={t.traffic.title} checked={s.map.traffic} onChange={(v) => s.setMap({ traffic: v })} />
      </Row>
    </>
  )
}

export function DensityRow({ s, big }: { s: SettingsModel; big?: boolean }) {
  const t = useTone()
  const d = useT().settings.density
  const level = s.map.density < 10 ? d.sparse : s.map.density < 18 ? d.medium : d.dense
  return (
    <Row stack title={d.title} desc={s.map.cars ? d.descOn : d.descOff}>
      <div className="flex items-center gap-4">
        <Slider label={d.title} value={s.map.density} min={DENSITY.min} max={DENSITY.max} onChange={(v) => s.setMap({ density: v })} disabled={!s.map.cars} />
        <span className={cn('w-28 shrink-0 text-right tabular-nums', big ? 'font-display text-[22px] font-bold' : 'text-[13px] font-semibold')}>
          {s.map.density}
          <span className={cn('ml-1 text-[11.5px] font-normal', t.muted)}>{d.unit}</span>
        </span>
      </div>
      <p className={cn('-mt-2 text-[12px]', t.muted)}>{level}</p>
    </Row>
  )
}

export function ShortcutRows() {
  const items = useT().settings.shortcuts
  return (
    <>
      {items.map(({ keys, label }) => (
        <Row key={label} title={label}>
          <span className="flex items-center gap-1">
            {keys.map((k, i) => (
              <span key={k} className="flex items-center gap-1">
                {i > 0 && <span className="text-[12px] opacity-50">+</span>}
                <Kbd>{k}</Kbd>
              </span>
            ))}
          </span>
        </Row>
      ))}
    </>
  )
}

export function DataRows({ s, compact }: { s: SettingsModel; compact?: boolean }) {
  const t = useTone()
  const { t: tr } = useI18n()
  const d = tr.settings.data
  const c = s.city
  return (
    <>
      <Row title={d.sourceTitle} desc={d.sourceDesc}>
        <span className={cn('inline-flex h-7 shrink-0 items-center gap-1.5 rounded-full px-3 text-[12px] font-medium', t.sub)}>
          <span className="size-1.5 rounded-full bg-signal-amber" /> {d.sample}
        </span>
      </Row>
      <Row title={d.streetsTitle} desc={c ? d.updated(c.built) : d.loading} stack={!compact}>
        {c && (
          <div className={cn('grid grid-cols-3 gap-2', compact && 'w-full')}>
            {[
              [tr.fmt.int(c.roads), d.roads],
              [c.tiles.length, d.tiles],
              [c.signals, d.signals],
            ].map(([v, l]) => (
              <div key={l as string} className={cn('rounded-xl px-3 py-2', t.sub)}>
                <p className="font-display text-[18px] font-bold tabular-nums">{v}</p>
                <p className={cn('text-[11.5px]', t.muted)}>{l}</p>
              </div>
            ))}
          </div>
        )}
      </Row>
      <Row title={d.mapTitle} desc={d.mapDesc}>
        <Icon icon="tabler:world" className={cn('size-5', t.muted)} />
      </Row>
    </>
  )
}

const KEYS = ['oqim.theme', 'oqim.motion', 'oqim.mapSettings.v3', 'oqim.sidebar']

export function ResetRow() {
  const t = useTone()
  const r = useT().settings.reset
  const [ask, setAsk] = useState(false)
  const reset = () => {
    for (const k of KEYS)
      try {
        localStorage.removeItem(k)
      } catch {
        /* saqlash yopiq */
      }
    location.reload()
  }
  return (
    <Row title={r.title} desc={r.desc}>
      {ask ? (
        <span className="flex shrink-0 gap-2">
          <button onClick={() => setAsk(false)} className={cn('h-9 rounded-full px-4 text-[13px] font-medium', t.chipOff)}>
            {r.cancel}
          </button>
          <button onClick={reset} className="h-9 rounded-full bg-signal-red px-4 text-[13px] font-medium text-white">
            {r.confirm}
          </button>
        </span>
      ) : (
        <button onClick={() => setAsk(true)} className={cn('h-9 shrink-0 rounded-full px-4 text-[13px] font-medium', t.chipOff)}>
          {r.ask}
        </button>
      )}
    </Row>
  )
}

/* Interfeys tili: tanlov shu brauzerda eslab qolinadi (landing va dashboard umumiy kalitdan foydalanadi) */
export function LanguageRow() {
  const { lang, setLang, t } = useI18n()
  return (
    <Row title={t.lang.settingsTitle} desc={t.lang.settingsDesc}>
      <Segmented id="lang" label={t.lang.settingsTitle} value={lang} onChange={setLang} options={LANGS.map((l) => ({ id: l, label: t.lang[l] }))} />
    </Row>
  )
}
