"""Tests for emergency pre-emption in SignalController."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.simulation.signals import (
    ALLRED_S,
    FIXED_GREEN_S,
    YELLOW_S,
    SignalController,
    fixed_decide,
)


def _make_controller() -> SignalController:
    return SignalController(fixed_decide, phase="NS", initial_green=FIXED_GREEN_S)


def test_preempt_ew_transitions_through_yellow_and_allred():
    ctrl = _make_controller()
    assert ctrl.is_green("NS")

    ctrl.preempt("EW")
    # Pre-emption must not immediately jump to EW green.
    assert not ctrl.is_green("EW")

    dt = 0.5
    elapsed = 0.0
    seen_states = [(ctrl.state, ctrl.phase)]

    # Advance in 0.5 s steps through 3 s yellow + 2 s all-red = 5 s.
    steps = int((YELLOW_S + ALLRED_S) / dt)
    for _ in range(steps):
        prev_state = (ctrl.state, ctrl.phase)
        switched = ctrl.tick(dt)
        elapsed += dt
        curr_state = (ctrl.state, ctrl.phase)

        # Must never jump directly from NS green to EW green.
        assert not (prev_state == ("green", "NS") and curr_state == ("green", "EW"))

        if curr_state != seen_states[-1]:
            seen_states.append(curr_state)

        if elapsed < YELLOW_S:
            assert ctrl.state == "yellow"
            assert not switched
        elif elapsed < YELLOW_S + ALLRED_S:
            assert ctrl.state == "allred"
            assert not switched
        else:
            assert ctrl.is_green("EW")
            assert switched

    assert seen_states == [
        ("green", "NS"),
        ("yellow", "NS"),
        ("allred", "NS"),
        ("green", "EW"),
    ]
    assert ctrl.is_green("EW")
    assert not ctrl.is_green("NS")


def test_preempt_ew_stays_green_while_active():
    ctrl = _make_controller()
    ctrl.preempt("EW")

    # Complete the yellow + all-red transition to EW green.
    ctrl.tick(YELLOW_S)
    ctrl.tick(ALLRED_S)
    assert ctrl.is_green("EW")

    # While pre-emption is active, EW must stay continuously green for >= 60 s.
    for _ in range(65):
        switched = ctrl.tick(1.0)
        assert not switched
        assert ctrl.is_green("EW")
        assert ctrl.state == "green"
        assert ctrl.phase == "EW"


def test_preempt_release_returns_to_normal_cycle():
    ctrl = _make_controller()
    ctrl.preempt("EW")

    ctrl.tick(YELLOW_S)
    ctrl.tick(ALLRED_S)
    assert ctrl.is_green("EW")

    # Hold EW green briefly, then release pre-emption.
    for _ in range(10):
        ctrl.tick(1.0)
    assert ctrl.is_green("EW")

    ctrl.preempt(None)

    # Normal fixed cycle should resume and transition back to NS green.
    ns_became_green = False
    for _ in range(int(FIXED_GREEN_S + YELLOW_S + ALLRED_S + 10)):
        ctrl.tick(1.0)
        if ctrl.is_green("NS"):
            ns_became_green = True
            break

    assert ns_became_green
    assert ctrl.state == "green"
    assert ctrl.phase == "NS"


def test_preempt_same_axis_does_not_interrupt_green():
    ctrl = _make_controller()
    ctrl.tick(5.0)
    remaining_before = ctrl.remaining
    assert ctrl.is_green("NS")

    ctrl.preempt("NS")
    assert ctrl.is_green("NS")
    assert ctrl.remaining == remaining_before

    # Stepping forward must keep NS green without entering yellow or all-red.
    for _ in range(40):
        switched = ctrl.tick(1.0)
        assert not switched
        assert ctrl.is_green("NS")
        assert ctrl.state == "green"
