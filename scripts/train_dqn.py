"""
OQIM — DQN svetofor agentini o'qitish

Muhit — server ishlatadigan svetofor modelining o'zi (src/simulation/signals.py): 3 s sariq +
2 s hamma qizil, 0.5 mashina/s, maksimal yashil 90 s. Shu sababli o'qitish va ish sharoiti
bir-biridan farq qilmaydi.

Kelish oqimi: epizodlarning yarmi shahar simulyatoridan yozib olingan chorraha oqimi, yarmi
keng oraliqdagi Poisson oqimi — agent faqat bitta yuklamaga o'rganib qolmasligi uchun.

Usul (B. Yuldoshev, "Adaptive Traffic Signal Control of an Isolated Urban Intersection with
Deep Q-Networks: A Paired, Multi-Seed Comparison with Rule-Based Controllers", 3.4-bo'lim):
    - mukofot faqat ideal serverdan ortiqcha navbatni jazolaydi (o'sishi va darajasi);
    - diskont faza davomiyligiga bog'liq (gamma har 15 s uchun);
    - epizod oxiri — vaqt chegarasi, terminal holat emas;
    - target tarmoq har 200 qarorda yangilanadi, double Q-learning;
    - tarmoq alohida validatsiya oqimida tanlanadi.

Faqat o'qitish uchun torch kerak (server uni import qilmaydi):
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    python scripts/train_dqn.py

Natija: data/dqn_weights.npz (W1..W4, b1..b4 + o'qitish ko'rsatkichlari).
Shahar simulyatsiyasida sinash: python scripts/evaluate_dqn.py
"""

import argparse
import copy
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Callable, List, Tuple

import numpy as np
import torch
import torch.nn as nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.ai.dqn_policy import ACTIONS, STATE_SIZE, DQNPolicy, make_state  # noqa: E402
from src.simulation.signals import (  # noqa: E402
    AXES, SATURATION_FLOW, QueueModel, SignalController, guard_max_green,
)

WEIGHTS_PATH = ROOT / "data" / "dqn_weights.npz"

# === SOZLAMALAR ===
EPISODES = 300
HORIZON_S = 3600
BATCH_SIZE = 64
GAMMA = 0.99                    # har 15 s uchun
EPSILON_END = 0.01
EPSILON_DECAY = 0.97
LR_START, LR_END = 1e-3, 1e-4
MEMORY_SIZE = 10_000
TARGET_UPDATE = 200             # qaror
ALPHA = 0.1                     # ortiqcha navbat darajasining og'irligi
W_IMBALANCE = 0.05
SELECT_FROM, SELECT_EVERY = 110, 10

# Simulyator seed'lari kesishmaydi; evaluate_dqn.py sinovda boshqalarini ishlatadi
TRAIN_SEEDS = range(100, 124)
VAL_SEEDS = range(200, 206)
WARMUP_S = 300                  # shahar simulyatorining boshlang'ich o'tish davri


# ──────────────────────────────────────
# Kelish oqimi
# ──────────────────────────────────────
def record_demand(seed: int) -> np.ndarray:
    """Shahar simulyatoridagi har bir chorrahaning kelish oqimi: (chorraha, soniya, o'q)."""
    from src.simulation.city_simulator import CitySimulator

    # Fiks rejimda siyosat qaror qilmaydi, shuning uchun oqim o'qitilayotgan agentga bog'liq emas;
    # o'qitilmagan tarmoq berilsa, data/dqn_weights.npz hali yo'q bo'lsa ham ishlaydi
    sim = CitySimulator(seed=seed, policy=ArrayPolicy(network_arrays(build_network())))
    sim.set_mode("fixed")
    out = np.zeros((len(sim.intersections), HORIZON_S, 2), dtype=np.int16)
    for t in range(-WARMUP_S, HORIZON_S):
        sim.step()
        if t >= 0:
            for i, it in enumerate(sim.intersections):
                out[i, t] = it.arrivals["NS"], it.arrivals["EW"]
    return out


def poisson_demand(rng: np.random.Generator) -> np.ndarray:
    """Har o'qqa 0.002–0.3 mashina/s (log-tekis): deyarli bo'sh ko'chadan sig'imdan oshguncha."""
    rates = np.exp(rng.uniform(np.log(0.002), np.log(0.3), size=2))
    return rng.poisson(rates, size=(HORIZON_S, 2))


# ──────────────────────────────────────
# Muhit
# ──────────────────────────────────────
def run_episode(demand: np.ndarray, decide: Callable[[QueueModel], Tuple[str, float]],
                on_second: Callable[[int, int], None] = lambda q, i: None) -> QueueModel:
    """Bitta chorraha, bitta oqim. on_second(navbat, ideal navbat) har soniya chaqiriladi."""
    model = QueueModel(None, decide=decide)
    ideal, credit = 0, 0.0
    for t, (ns, ew) in enumerate(demand.tolist()):
        model.tick(float(t), {"NS": ns, "EW": ew})
        # Ideal server: ikkala o'qqa birga, yo'qotishsiz xizmat qiladi
        ideal += ns + ew
        credit = min(credit + SATURATION_FLOW, 1.0) if ideal == 0 else credit + SATURATION_FLOW
        while credit >= 1.0 and ideal:
            ideal -= 1
            credit -= 1.0
        on_second(sum(len(model.queues[a]) for a in AXES), ideal)
    return model


def decide_with(act: Callable[[np.ndarray], int]) -> Callable[[QueueModel], Tuple[str, float]]:
    """Harakat tanlovchini svetofor qaroriga aylantiradi (90 s cheklovi bilan)."""
    def decide(model: QueueModel) -> Tuple[str, float]:
        ns, ew = len(model.queues["NS"]), len(model.queues["EW"])
        axis, green = ACTIONS[act(make_state(ns, ew, model.controller.phase))]
        axis, _ = guard_max_green(model.controller, axis, green, ns, ew)
        return axis, float(green)
    return decide


def mean_queue(demands: List[np.ndarray], make_decide) -> float:
    """Oqimlar bo'yicha o'rtacha navbat (mashina) — kutish vaqtiga mutanosib."""
    total = 0
    for demand in demands:
        samples: List[int] = []
        run_episode(demand, make_decide(), lambda q, _i: samples.append(q))
        total += float(np.mean(samples))
    return total / len(demands)


# ──────────────────────────────────────
# O'qitish
# ──────────────────────────────────────
def build_network() -> nn.Sequential:
    return nn.Sequential(
        nn.Linear(STATE_SIZE, 128), nn.ReLU(),
        nn.Linear(128, 128), nn.ReLU(),
        nn.Linear(128, 64), nn.ReLU(),
        nn.Linear(64, len(ACTIONS)),
    )


def network_arrays(net: nn.Sequential) -> dict:
    arrays = {}
    for i, layer in enumerate([m for m in net if isinstance(m, nn.Linear)], start=1):
        arrays[f"W{i}"] = layer.weight.detach().numpy().T.astype(np.float32)   # (in, out)
        arrays[f"b{i}"] = layer.bias.detach().numpy().astype(np.float32).copy()
    return arrays


class Replay:
    def __init__(self, capacity: int):
        self.s = np.zeros((capacity, STATE_SIZE), np.float32)
        self.s2 = np.zeros_like(self.s)
        self.a = np.zeros(capacity, np.int64)
        self.r = np.zeros(capacity, np.float32)
        self.discount = np.zeros(capacity, np.float32)
        self.capacity, self.count = capacity, 0

    def push(self, s, a, r, s2, discount):
        i = self.count % self.capacity
        self.s[i], self.a[i], self.r[i], self.s2[i], self.discount[i] = s, a, r, s2, discount
        self.count += 1

    def sample(self, rng: np.random.Generator, n: int):
        idx = rng.integers(0, min(self.count, self.capacity), n)
        return [torch.from_numpy(x[idx]) for x in (self.s, self.a, self.r, self.s2, self.discount)]


class Learner:
    """Qarorlar orasida mukofotni yig'adi va har qarorda bitta gradient qadami bajaradi."""

    def __init__(self, seed: int):
        random.seed(seed)
        torch.manual_seed(seed)
        self.rng = np.random.default_rng(seed)
        self.net = build_network()
        self.target = copy.deepcopy(self.net)
        self.opt = torch.optim.Adam(self.net.parameters(), lr=LR_START)
        self.memory = Replay(MEMORY_SIZE)
        self.epsilon = 1.0
        self.decisions = 0
        self.start_episode()

    def start_episode(self):
        self.prev = None
        self.last_excess = 0
        self.excess: List[int] = []

    def on_second(self, queue: int, ideal: int):
        self.excess.append(queue - ideal)

    def act(self, state: np.ndarray, ns: int, ew: int) -> int:
        if self.prev is not None and self.excess:
            # Epizod oxirida qolgan chala faza saqlanmaydi: vaqt chegarasi terminal holat emas
            units = len(self.excess) / 15.0
            growth = self.excess[-1] - self.last_excess
            rho = abs(ns - ew) / (ns + ew + 10.0)
            reward = -(growth + ALPHA * units * float(np.mean(self.excess))) / 8.0
            reward -= W_IMBALANCE * units * rho
            self.memory.push(*self.prev, reward, state, GAMMA ** units)
            self.learn()
        if self.excess:
            self.last_excess = self.excess[-1]
        self.excess = []

        if self.rng.random() < self.epsilon:
            action = int(self.rng.integers(len(ACTIONS)))
        else:
            with torch.no_grad():
                action = int(self.net(torch.from_numpy(state)).argmax())
        self.prev = (state, action)
        return action

    def learn(self):
        self.decisions += 1
        if self.memory.count >= BATCH_SIZE:
            s, a, r, s2, discount = self.memory.sample(self.rng, BATCH_SIZE)
            q = self.net(s).gather(1, a[:, None])[:, 0]
            with torch.no_grad():
                best = self.net(s2).argmax(1, keepdim=True)
                goal = r + discount * self.target(s2).gather(1, best)[:, 0]
            loss = nn.functional.smooth_l1_loss(q, goal)
            self.opt.zero_grad()
            loss.backward()
            nn.utils.clip_grad_norm_(self.net.parameters(), 10.0)
            self.opt.step()
        if self.decisions % TARGET_UPDATE == 0:
            self.target.load_state_dict(self.net.state_dict())


class ArrayPolicy(DQNPolicy):
    """Faylsiz NumPy siyosat — validatsiya server bilan bir xil hisobda o'tadi."""

    def __init__(self, arrays: dict):
        self.layers = [(arrays[f"W{i}"], arrays[f"b{i}"]) for i in range(1, 5)]
        self.info = {}


def validation_score(make_decide, groups: List[Tuple[List[np.ndarray], float]]) -> float:
    """
    Fiks taymerga nisbatan navbat (1 dan kichik — yaxshi), guruhlar bo'yicha o'rtacha.
    Nisbat kerak: aks holda bir nechta og'ir oqim yengil shahar oqimini bosib ketadi.
    """
    return float(np.mean([mean_queue(demands, make_decide) / fixed for demands, fixed in groups]))


def train(seed: int, city: np.ndarray, groups) -> Tuple[float, int, dict]:
    """Bitta mustaqil o'qitish: (validatsiya bahosi, epizod, og'irliklar)."""
    torch.set_num_threads(1)
    learner = Learner(seed)
    best = (float("inf"), 0, {})
    for episode in range(1, EPISODES + 1):
        for group in learner.opt.param_groups:
            group["lr"] = LR_START * (LR_END / LR_START) ** (episode / EPISODES)
        if learner.rng.random() < 0.5:
            demand = city[learner.rng.integers(len(city))]
        else:
            demand = poisson_demand(learner.rng)
        if learner.rng.random() < 0.5:
            demand = demand[:, ::-1]        # NS/EW simmetriyasi: o'q nomi ustunlik bermasin
        learner.start_episode()

        def decide(model: QueueModel) -> Tuple[str, float]:
            ns, ew = len(model.queues["NS"]), len(model.queues["EW"])
            return decide_with(lambda s: learner.act(s, ns, ew))(model)

        run_episode(demand, decide, learner.on_second)
        learner.epsilon = max(EPSILON_END, learner.epsilon * EPSILON_DECAY)

        if episode >= SELECT_FROM and episode % SELECT_EVERY == 0:
            arrays = network_arrays(learner.net)
            policy = ArrayPolicy(arrays)
            score = validation_score(lambda: decide_with(policy.act), groups)
            if score < best[0]:
                best = (score, episode, arrays)
    return best


def fixed_rule() -> Callable[[QueueModel], Tuple[str, float]]:
    return lambda m: ("EW" if m.controller.phase == "NS" else "NS", 30.0)


def _train_job(args) -> Tuple[float, int, dict]:
    return train(*args)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="DQN svetofor agentini o'qitish")
    parser.add_argument("--runs", type=int, default=10, help="mustaqil o'qitishlar soni")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 4))
    parser.add_argument("--out", type=Path, default=WEIGHTS_PATH)
    args = parser.parse_args()

    with ProcessPoolExecutor(args.workers) as pool:
        print("Shahar simulyatoridan kelish oqimi yozilmoqda…")
        recorded = list(pool.map(record_demand, [*TRAIN_SEEDS, *VAL_SEEDS]))
        city = np.concatenate(recorded[:len(TRAIN_SEEDS)])
        val_city = np.concatenate(recorded[len(TRAIN_SEEDS):])
        rng = np.random.default_rng(10_000)
        groups = [(d, mean_queue(d, fixed_rule))
                  for d in (list(val_city), [poisson_demand(rng) for _ in range(40)])]

        print(f"{args.runs} ta mustaqil o'qitish, har biri {EPISODES} epizod…")
        results = list(pool.map(_train_job, [(s, city, groups) for s in range(args.runs)]))

    for seed, (score, episode, _) in enumerate(results):
        print(f"  seed {seed}: navbat fiks 30/30 ga nisbatan {score:.3f} (epizod {episode})")
    best_seed = min(range(len(results)), key=lambda i: results[i][0])
    score, episode, arrays = results[best_seed]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    np.savez(args.out, **arrays, episodes=EPISODES, selected_episode=episode, seed=best_seed,
             runs=args.runs, val_queue_vs_fixed30=score,
             val_queue_vs_fixed30_runs_mean=float(np.mean([r[0] for r in results])))
    print(f"✅ Saqlandi: {args.out} (seed {best_seed})")


if __name__ == "__main__":
    main()
