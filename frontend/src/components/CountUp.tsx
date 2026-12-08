import { useEffect, useRef } from 'react'
import { animate, motion, useInView, useMotionValue, useReducedMotion, useTransform } from 'motion/react'
import { useT } from '@/i18n/context'

/* Ekranga chiqqanda 0 dan qiymatgacha sanaydi (bir marta). Ming bo‘yicha ajratish tilga qarab: 770 000 / 770,000.
   Matnni Motion qiymati yangilaydi — React qayta render qilinmaydi. */
export function CountUp({ to, suffix = '', duration = 1.6 }: { to: number; suffix?: string; duration?: number }) {
  const ref = useRef<HTMLSpanElement>(null)
  const fmt = useT().fmt.int
  const inView = useInView(ref, { once: true, amount: 0.6 })
  const reduce = useReducedMotion()
  const value = useMotionValue(reduce ? to : 0)
  const text = useTransform(value, (v) => fmt(v) + suffix)

  // til almashganda sanash tugagan bo‘lsa ham matn yangilansin (Motion qiymati o‘zgarmaydi)
  useEffect(() => {
    if (ref.current) ref.current.textContent = fmt(value.get()) + suffix
  }, [fmt, suffix, value])

  useEffect(() => {
    if (!inView) return
    if (reduce) return value.set(to)
    const c = animate(value, to, { duration, ease: [0.22, 1, 0.36, 1] })
    return () => c.stop()
  }, [inView, reduce, to, duration, value])

  return (
    <motion.span ref={ref} className="tabular-nums">
      {text}
    </motion.span>
  )
}
