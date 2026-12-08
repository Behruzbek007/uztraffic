import { createContext, useContext } from 'react'
import { uz, type Dict } from './uz'

/* Til: standart — o‘zbekcha. Komponentlar `useT()` bilan matn oladi; til almashganda hamma qayta chiziladi.
   Kontekst va hook’lar Provider.tsx’dan alohida: komponent faylidan faqat komponent eksport qilinadi
   (react-refresh “tez yangilash” shuni talab qiladi). */
export type Lang = 'uz' | 'en'
export const LANGS: readonly Lang[] = ['uz', 'en']
export const LANG_KEY = 'oqim.lang'

export type I18n = { lang: Lang; setLang: (l: Lang) => void; t: Dict }

export const I18nContext = createContext<I18n>({ lang: 'uz', setLang: () => {}, t: uz })

export const useI18n = () => useContext(I18nContext)
export const useT = () => useContext(I18nContext).t
