"""The maximum-green guard must hand the green to the other axis.

The guard allows a decision when the current green plus the requested green is
exactly MAX_GREEN_S, and preempts only above it. These cases pin that boundary,
including the mirrored EW phase.
"""

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ai.dqn_policy import ACTIONS, DQNPolicy
from src.simulation.signals import MAX_GREEN_S, SignalController, dqn_decide


class PreferAction(DQNPolicy):
    """Tiny policy: one action always has the highest Q-value."""

    def __init__(self, action: int) -> None:
        self.action = action

    def q_values(self, states) -> np.ndarray:
        q = np.zeros(len(ACTIONS), dtype=float)
        q[self.action] = 1.0
        return q


def decide(phase: str, ns_queue: int, ew_queue: int, green_time: float, action: int):
    policy = PreferAction(action)
    controller = SignalController(
        lambda c: dqn_decide(policy, c, ns_queue, ew_queue)[:2],
        phase=phase,
        initial_green=30.0,
    )
    controller.green_time = green_time
    axis, green, _action, _q, guarded = dqn_decide(policy, controller, ns_queue, ew_queue)
    return axis, green, guarded


@pytest.mark.parametrize(
    "phase, ns_queue, ew_queue, green_time, action, expected_axis, expected_guarded",
    [
        # 60 + 30 == 90: still allowed, even with cars waiting on the other axis.
        ("NS", 0, 3, 60.0, 2, "NS", False),
        # 61 + 30 > 90: preempt, even with cars waiting.
        ("NS", 0, 3, 61.0, 2, "EW", True),
        # Over the limit but nobody waiting on EW: keep green.
        ("NS", 0, 0, 61.0, 2, "NS", False),
        # Mirrored EW phase.
        ("EW", 3, 0, 60.0, 3, "EW", False),
        ("EW", 3, 0, 61.0, 3, "NS", True),
        ("EW", 0, 0, 61.0, 3, "EW", False),
    ],
)
def test_max_green_guard_boundary(
    phase, ns_queue, ew_queue, green_time, action, expected_axis, expected_guarded
):
    axis, green, guarded = decide(phase, ns_queue, ew_queue, green_time, action)

    assert axis == expected_axis
    assert guarded is expected_guarded
    assert green == float(ACTIONS[action][1])