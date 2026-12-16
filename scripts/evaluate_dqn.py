"""
OQIM — DQN agentini shahar simulyatsiyasida sinash

Ikki o'lchov (seed'lar o'qitish va validatsiyada ishlatilmagan):
  1. Soya navbatlar: har chorrahadagi bir xil kelish oqimi har bir boshqaruvchiga beriladi.
     DQN va fiks taymerdan tashqari, o'qitish talab qilmaydigan ikki oddiy qoida ham bor —
     ularsiz foyda o'rganishdanmi yoki shunchaki navbatni ko'rishdanmi, bilib bo'lmaydi.
  2. Ko'rinadigan shahar: butun tarmoq DQN bilan va fiks taymer bilan alohida yuritiladi.

Protokol: 240 mashina, 30 daqiqa, oxirgi 5 daqiqadagi o'rtacha kutish (README "Results").

    python scripts/evaluate_dqn.py --seeds 1000-1029
"""

import argparse
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ai.dqn_policy import WEIGHTS_PATH, DQNPolicy  # noqa: E402
from src.simulation.city_simulator import CitySimulator  # noqa: E402
from src.simulation.signals import QueueModel, guard_max_green, other_axis  # noqa: E402

DURATION_S = 1800


def fixed_rule(green: float):
    return lambda m: (other_axis(m.controller.phase), green)


def _queues(m: QueueModel) -> Tuple[int, int]:
    """(joriy o'qdagi, qarama-qarshi o'qdagi navbat)."""
    phase = m.controller.phase
    return len(m.queues[phase]), len(m.queues[other_axis(phase)])


def longest_queue(m: QueueModel) -> Tuple[str, float]:
    own, other = _queues(m)
    return _guarded(m, other_axis(m.controller.phase) if other > own else m.controller.phase)


def actuated(m: QueueModel) -> Tuple[str, float]:
    """Navbat tugaguncha yashil; boshqa o'qda kutayotgan bo'lsagina almashadi."""
    own, other = _queues(m)
    switch = own == 0 and other > 0
    return _guarded(m, other_axis(m.controller.phase) if switch else m.controller.phase)


def _guarded(m: QueueModel, axis: str) -> Tuple[str, float]:
    ns, ew = len(m.queues["NS"]), len(m.queues["EW"])
    return guard_max_green(m.controller, axis, 15.0, ns, ew)[0], 15.0


CONTROLLERS = {
    "DQN": None,
    "Fiks 30/30 s": fixed_rule(30.0),
    "Fiks 15/15 s": fixed_rule(15.0),
    "Uzun navbat birinchi": longest_queue,
    "Navbat tugaguncha (actuated)": actuated,
}


def run_city(seed: int, mode: str, policy: DQNPolicy) -> Tuple[float, np.ndarray]:
    """(ko'rinadigan o'rtacha kutish, kelish oqimi)."""
    sim = CitySimulator(seed=seed, policy=policy)
    sim.set_mode(mode)
    arrivals = np.zeros((len(sim.intersections), DURATION_S, 2), dtype=np.int16)
    for t in range(DURATION_S):
        sim.step()
        for i, it in enumerate(sim.intersections):
            arrivals[i, t] = it.arrivals["NS"], it.arrivals["EW"]
    waits = [w for it in sim.intersections for w in [w for _, w in it.served] + it.waiting]
    return float(np.mean(waits)), arrivals


def evaluate_seed(args: Tuple[int, Path]) -> Dict[str, List[float]]:
    seed, weights = args
    policy = DQNPolicy(weights)
    visible_ai, arrivals = run_city(seed, "ai", policy)
    visible_fixed, _ = run_city(seed, "fixed", policy)
    result = {"visible": [visible_ai, visible_fixed]}
    for name, decide in CONTROLLERS.items():
        waits: List[float] = []
        for demand in arrivals.tolist():
            model = QueueModel(policy if decide is None else None, decide=decide)
            for t, (ns, ew) in enumerate(demand, start=1):
                model.tick(float(t), {"NS": ns, "EW": ew})
            waits.extend(model.wait_samples(float(DURATION_S)))
        result[name] = [float(np.mean(waits)), float(np.percentile(waits, 95)), max(waits)]
    return result


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="DQN agentini shahar simulyatsiyasida sinash")
    parser.add_argument("--seeds", default="1000-1029", help="oraliq, masalan 1000-1029")
    parser.add_argument("--weights", type=Path, default=WEIGHTS_PATH)
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 4))
    args = parser.parse_args()
    first, last = (int(x) for x in args.seeds.split("-"))
    seeds = range(first, last + 1)

    with ProcessPoolExecutor(args.workers) as pool:
        rows = list(pool.map(evaluate_seed, [(s, args.weights) for s in seeds]))

    fixed = np.array([r["Fiks 30/30 s"][0] for r in rows])
    print(f"Soya navbatlar — bir xil kelish oqimi, {len(rows)} seed ({args.seeds})")
    print(f"{'Boshqaruvchi':<30}{'kutish':>8}{'p95':>8}{'maks.':>8}{'fiksga nisb.':>14}{'yaxshi':>9}")
    for name in CONTROLLERS:
        wait, p95, longest = np.array([r[name] for r in rows]).T
        change = 100 * (wait.mean() / fixed.mean() - 1)
        print(f"{name:<30}{wait.mean():>8.1f}{p95.mean():>8.1f}{longest.max():>8.0f}"
              f"{change:>+13.1f}%{int((wait < fixed).sum()):>6}/{len(rows)}")

    ai, fx = np.array([r["visible"] for r in rows]).T
    print(f"\nKo'rinadigan shahar: DQN {ai.mean():.1f} s, fiks 30/30 {fx.mean():.1f} s "
          f"({100 * (ai.mean() / fx.mean() - 1):+.1f}%), DQN yaxshi: {int((ai < fx).sum())}/{len(rows)}")


if __name__ == "__main__":
    main()
