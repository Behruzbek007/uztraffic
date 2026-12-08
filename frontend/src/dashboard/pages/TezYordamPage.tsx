import { Placeholder } from './Placeholder'
import { useT } from '@/i18n/context'

/* Tez yordam */
export function TezYordamPage() {
  const t = useT()
  return <Placeholder icon="tabler:ambulance" text={t.shell.soonEmergency} />
}
