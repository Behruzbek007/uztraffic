import { useEffect } from 'react'
import { MotionConfig } from 'motion/react'
import { initSmoothScroll } from '@/lib/smoothScroll'
import { Nav } from '@/sections/nav/Nav'
import { ScrollBar } from '@/components/ScrollBar'
import { Hero } from '@/sections/Hero'
import { Features } from '@/sections/Features'
import { About } from '@/sections/About'
import { Steps } from '@/sections/Steps'
import { Cta } from '@/sections/Cta'
import { Footer } from '@/sections/Footer'
import { useT } from '@/i18n/context'

export default function App() {
  const t = useT()
  useEffect(() => initSmoothScroll(), [])

  // sarlavha va tavsif tilga ergashadi (index.html’dagisi — faqat birinchi kadrgacha)
  useEffect(() => {
    document.title = t.meta.landingTitle
    document.querySelector('meta[name="description"]')?.setAttribute('content', t.meta.landingDesc)
  }, [t])

  return (
    // reducedMotion="user": tizimda harakat kamaytirilgan bo‘lsa, transform animatsiyalari o‘chadi
    <MotionConfig reducedMotion="user">
      <Nav />
      <main>
        <Hero />
        <Features />
        <About />
        <Steps />
        <Cta />
      </main>
      <Footer />
      <ScrollBar />
    </MotionConfig>
  )
}
