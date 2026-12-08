import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react'
import { en } from './en'
import { I18nContext, LANG_KEY, type Lang } from './context'
import { uz } from './uz'

const DICTS = { uz, en }

const read = (): string | null => {
  try {
    return localStorage.getItem(LANG_KEY)
  } catch {
    return null
  }
}

/* Boshlang‘ich til: saqlangani bo‘lsa — o‘sha. Aks holda o‘zbekcha; faqat brauzer tili inglizcha
   bo‘lsa (xalqaro tashrif buyuruvchi) inglizcha ochiladi. Ruscha va boshqa tillar o‘zbekchaga tushadi:
   Toshkentdagi ruscha brauzerlar uchun inglizcha emas, loyihaning o‘z tili to‘g‘riroq. */
function initial(): Lang {
  const saved = read()
  if (saved === 'uz' || saved === 'en') return saved
  return typeof navigator !== 'undefined' && navigator.language?.toLowerCase().startsWith('en') ? 'en' : 'uz'
}

export function LangProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>(initial)

  const setLang = useCallback((l: Lang) => {
    setLangState(l)
    try {
      localStorage.setItem(LANG_KEY, l)
    } catch {
      /* saqlash yopiq — faqat shu sessiya */
    }
  }, [])

  // ekran o‘qiydigan dasturlar va brauzer tarjimoni to‘g‘ri tilni bilsin
  useEffect(() => {
    document.documentElement.lang = lang
  }, [lang])

  // boshqa tabda (masalan, landing ↔ dashboard) til o‘zgarsa, shu tab ham ergashadi
  useEffect(() => {
    const onStorage = (e: StorageEvent) => {
      if (e.key === LANG_KEY && (e.newValue === 'uz' || e.newValue === 'en')) setLangState(e.newValue)
    }
    addEventListener('storage', onStorage)
    return () => removeEventListener('storage', onStorage)
  }, [])

  const value = useMemo(() => ({ lang, setLang, t: DICTS[lang] }), [lang, setLang])
  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>
}
