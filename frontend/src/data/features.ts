/* Imkoniyatlar kartalari: rasmlar shu yerda, matnlar (sarlavha, izoh, alt) — i18n/uz.ts va en.ts’dagi
   `features.items` da, shu tartibda. */
export type Feature = {
  title: string
  chip: string
  text: string
  meta: [string, string]
  img: string
  alt: string
}

export const FEATURE_IMGS = [
  '/photos/tlNight.webp',
  '/photos/aerial.webp',
  '/photos/nightHw.webp',
  '/photos/amb.webp',
  '/photos/phone.webp',
  '/photos/tcity.webp',
] as const
