/* Serverdan har soniyada keladigan Snapshot — docs/dashboard-api.md kontraktining nusxasi.
   Kontrakt o‘zgarsa, shu fayl ham birga o‘zgaradi. Koordinatalar WGS84, hamma raqam simulyatsiyadan. */
export type Vehicle = {
  id: string
  lat: number
  lng: number
  heading: number
  speed: number // km/soat
  type: 'car' | 'bus' | 'truck' | 'ambulance'
  emergency: boolean
}

export type Intersection = {
  id: string
  name: string
  lat: number
  lng: number
  phase: 'NS' | 'EW'
  state: 'green' | 'yellow' | 'allred'
  remaining: number // s
  queue: { ns: number; ew: number }
  wait: number // s
  action: 0 | 1 | 2 | 3 // NS15, EW15, NS30, EW30
  q: [number, number, number, number]
  preempted: boolean
}

export type Zone = {
  id: string
  lat: number
  lng: number
  radius: number // m
  count: number
  level: 'light' | 'moderate' | 'heavy'
}

export type Emergency = {
  id: string
  route: [number, number][]
  intersections: string[]
  eta: number // s
  vehicleId: string
}

/* Kontraktda “Event” — brauzerning global Event turi bilan adashmasligi uchun nomi boshqa */
export type TrafficEvent = {
  id: string
  t: string
  kind: 'phase' | 'zone' | 'emergency' | 'mode' | 'gps'
  text: string
  intersectionId?: string
}

export type Snapshot = {
  t: string
  mode: 'ai' | 'fixed'
  stats: {
    vehicles: number
    avgSpeed: number // km/soat
    avgWait: number // s
    avgWaitAi: number // s
    avgWaitFixed: number // s
    congestion: number // 0–100
  }
  vehicles: Vehicle[]
  intersections: Intersection[]
  zones: Zone[]
  emergency: Emergency | null
  events: TrafficEvent[]
}
