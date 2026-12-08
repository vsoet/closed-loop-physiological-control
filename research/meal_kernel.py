"""Reference two-stage meal-appearance kernel for synthetic research.

Only transforms a supplied virtual event tape. It neither detects meals nor
calculates insulin. Rates and state amounts are research-model parameters.
"""
from math import exp, expm1, isfinite

def propagate(state, dt, k1, k2):
    """Exact homogeneous propagation for x'=-k1*x, y'=k1*x-k2*y."""
    x, y = state
    if not (all(isfinite(v) for v in (x, y, dt, k1, k2)) and
            x >= 0 and y >= 0 and dt >= 0 and k1 > 0 and k2 > 0):
        raise ValueError("invalid virtual kernel state or time")
    e1, e2 = exp(-k1 * dt), exp(-k2 * dt)
    delta = abs(k1-k2)
    if delta == 0:
        z = k1 * dt
        cross = z * e1 if isfinite(z) else 0.0
    else:
        cross = k1 * exp(-min(k1, k2)*dt) * (-expm1(-delta*dt) / delta)
    return e1*x, e2*y + cross*x

def apply_virtual_events(initial, t0, t1, events, k1, k2):
    """Compose exact propagation with jumps in (t0, t1], in time order."""
    if not (isfinite(t0) and isfinite(t1) and t1 >= t0):
        raise ValueError("invalid interval")
    state = initial
    cursor = t0
    for time, mark in events:
        if not (isfinite(mark) and isfinite(time) and
                t0 < time <= t1 and cursor <= time and mark >= 0):
            raise ValueError("invalid or out-of-order virtual event")
        x, y = propagate(state, time-cursor, k1, k2)
        state = x + mark, y
        cursor = time
    return propagate(state, t1-cursor, k1, k2)
