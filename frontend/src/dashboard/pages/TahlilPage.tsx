import { createPortal } from 'react-dom'
import { usePageActions } from '../chrome'
import { useTone } from '../chorrahalar/shared'
import { TahlilReport } from '../tahlil/TahlilReport'
import { useComparison } from '../tahlil/useComparison'
import { LiveBadge } from '../xarita/ui'

/* AI tahlil — AI va fiks taymer natijalari hisoboti (serverdagi simulyatsiyadan, jonli) */
export function TahlilPage() {
  const t = useTone()
  const slot = usePageActions()
  const { data, offline } = useComparison()
  return (
    <>
      {slot && (data || offline) && createPortal(<LiveBadge tone={t.dark ? 'dark' : 'light'} offline={offline} />, slot)}
      <TahlilReport data={data} offline={offline} />
    </>
  )
}
