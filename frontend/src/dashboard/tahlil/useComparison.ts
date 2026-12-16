import { useEffect, useState } from 'react'

/* Serverdagi AI ↔ fiks taymer solishtiruvi (GET /api/comparison, docs/dashboard-api.md).
   Ikkala raqam ham simulyatsiyadan: bir xil kelish oqimida parallel yuradigan soya navbatlar. */
export type Comparison = {
  t: string
  elapsed: number
  window: number
  ai: number | null
  fixed: number | null
  points: { t: string; ai: number; fixed: number }[]
  intersections: { id: string; name: string; ai: number | null; fixed: number | null }[]
}

const POLL_MS = 3000

/* offline — oxirgi so‘rov muvaffaqiyatsiz; data eskisicha qoladi, sahifa buni belgilab ko‘rsatadi */
export function useComparison() {
  const [state, setState] = useState<{ data: Comparison | null; offline: boolean }>({ data: null, offline: false })

  useEffect(() => {
    const abort = new AbortController()
    let timer = 0
    const poll = async () => {
      try {
        // yashirin tabda so‘rov yubormaymiz, lekin taymer yuradi — qaytganda o‘zi yangilanadi
        if (!document.hidden) {
          const res = await fetch('/api/comparison', { signal: abort.signal })
          if (!res.ok) throw new Error(String(res.status))
          const data = (await res.json()) as Comparison
          setState({ data, offline: false })
        }
      } catch {
        if (abort.signal.aborted) return
        setState((s) => ({ ...s, offline: true }))
      }
      if (!abort.signal.aborted) timer = window.setTimeout(poll, POLL_MS)
    }
    void poll()
    return () => {
      abort.abort()
      window.clearTimeout(timer)
    }
  }, [])

  return state
}
