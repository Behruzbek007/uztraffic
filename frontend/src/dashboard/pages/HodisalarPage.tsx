import { Placeholder } from './Placeholder'
import { useT } from '@/i18n/context'

/* Hodisalar */
export function HodisalarPage() {
  const t = useT()
  return <Placeholder icon="tabler:bell" text={t.shell.soonEvents} />
}
