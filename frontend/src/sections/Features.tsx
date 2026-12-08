import { motion } from 'motion/react'
import { CoverFlow } from '@/components/CoverFlow'
import { SectionTag } from '@/components/SectionTag'
import { FEATURE_IMGS, type Feature } from '@/data/features'
import { useT } from '@/i18n/context'
import { reveal } from '@/lib/motion'

export function Features() {
  const t = useT()
  const items: Feature[] = FEATURE_IMGS.map((img, i) => ({ ...t.features.items[i], img }))
  return (
    <section id="imkoniyatlar" className="scroll-mt-16 overflow-x-clip pt-24 pb-20 md:pt-32">
      <motion.div {...reveal} className="mx-auto flex max-w-[900px] flex-col items-center px-5 text-center">
        <SectionTag>{t.features.tag}</SectionTag>
        <h2 className="display mt-6 text-[clamp(36px,5.2vw,64px)]">
          {t.features.titlePre}<span className="accent">{t.features.titleAccent1}</span>
          <br />
          <span className="accent">{t.features.titleAccent2}</span>{t.features.titlePost}
        </h2>
      </motion.div>

      <motion.div {...reveal} className="mt-12">
        <CoverFlow items={items} start={2} />
      </motion.div>
    </section>
  )
}
