import { useSyncExternalStore } from 'react'
import type { Snapshot } from './types'

/* Serverdagi jonli holat: WebSocket /ws/realtime, u uzilsa — GET /api/state.
   Ulanish modul darajasida bitta: nechta komponent o‘qisa ham server bitta mijozni ko‘radi.

   live    — ma’lumot kelyapti (WebSocket yoki zaxira so‘rov orqali)
   offline — ikkalasi ham ishlamayapti; snapshot’da oxirgi olingan holat qoladi */
export type LiveState = { snapshot: Snapshot | null; status: 'connecting' | 'live' | 'offline' }

const POLL_MS = 2000
const RETRY_MIN_MS = 1000
const RETRY_MAX_MS = 10_000
// Server har soniyada yuboradi. Wi-Fi uzilsa yoki noutbuk uxlab tursa, brauzer close hodisasini
// daqiqalab bermasligi mumkin — shuncha jimlikdan keyin aloqani o‘zimiz uzilgan deb hisoblaymiz.
const SILENCE_MS = 5000
// Sahifa almashganda eski sahifa yangisidan oldin yo‘qoladi; shu oraliqda ulanishni uzib-ulamaymiz
const LINGER_MS = 2000

const INITIAL: LiveState = { snapshot: null, status: 'connecting' }

let state = INITIAL
const listeners = new Set<() => void>()

let socket: WebSocket | null = null
let attempt = 0
let retryTimer = 0
let silenceTimer = 0
let lingerTimer = 0
let stopPolling: (() => void) | null = null

function publish(next: LiveState) {
  state = next
  listeners.forEach((notify) => notify())
}

function connect() {
  const scheme = location.protocol === 'https:' ? 'wss' : 'ws'
  const ws = new WebSocket(`${scheme}://${location.host}/ws/realtime`)
  socket = ws
  watchSilence(ws)
  ws.onmessage = (e: MessageEvent<string>) => {
    if (socket !== ws) return
    attempt = 0
    stopPolling?.()
    watchSilence(ws)
    publish({ snapshot: JSON.parse(e.data) as Snapshot, status: 'live' })
  }
  ws.onclose = () => reconnect(ws) // xato bo‘lsa ham brauzer undan keyin close beradi
}

function watchSilence(ws: WebSocket) {
  clearTimeout(silenceTimer)
  silenceTimer = window.setTimeout(() => reconnect(ws), SILENCE_MS)
}

function reconnect(ws: WebSocket) {
  if (socket !== ws) return
  socket = null
  clearTimeout(silenceTimer)
  ws.close()
  retryTimer = window.setTimeout(connect, Math.min(RETRY_MIN_MS * 2 ** attempt, RETRY_MAX_MS))
  attempt += 1
  startPolling()
}

/* WebSocket qaytguncha holatni oddiy so‘rov bilan olib turamiz */
function startPolling() {
  if (stopPolling) return
  let stopped = false
  let timer = 0
  let request: AbortController | null = null

  const poll = async () => {
    // yashirin tabda so‘rov yubormaymiz, lekin taymer yuradi — qaytganda o‘zi yangilanadi
    if (!document.hidden) {
      const abort = new AbortController()
      request = abort
      const timeout = window.setTimeout(() => abort.abort(), SILENCE_MS)
      try {
        const res = await fetch('/api/state', { signal: abort.signal })
        if (!res.ok) throw new Error(String(res.status))
        const snapshot = (await res.json()) as Snapshot
        if (!stopped) publish({ snapshot, status: 'live' })
      } catch {
        if (!stopped && state.status !== 'offline') publish({ ...state, status: 'offline' })
      } finally {
        clearTimeout(timeout)
      }
    }
    if (!stopped) timer = window.setTimeout(poll, POLL_MS)
  }

  stopPolling = () => {
    stopped = true
    stopPolling = null
    clearTimeout(timer)
    request?.abort()
  }
  void poll()
}

function shutdown() {
  const ws = socket
  socket = null
  attempt = 0
  clearTimeout(retryTimer)
  clearTimeout(silenceTimer)
  stopPolling?.()
  ws?.close()
  state = INITIAL // keyingi safar eskirgan holat “jonli” bo‘lib ko‘rinmasin
}

function subscribe(listener: () => void) {
  // ulanish yo‘q bo‘lsagina boshlaymiz: linger davrida qaytgan komponent borini davom ettiradi
  if (listeners.size === 0 && !lingerTimer) connect()
  clearTimeout(lingerTimer)
  lingerTimer = 0
  listeners.add(listener)

  return () => {
    listeners.delete(listener)
    if (listeners.size > 0) return
    lingerTimer = window.setTimeout(() => {
      lingerTimer = 0
      shutdown()
    }, LINGER_MS)
  }
}

const getState = () => state

export function useSnapshot(): LiveState {
  return useSyncExternalStore(subscribe, getState)
}
