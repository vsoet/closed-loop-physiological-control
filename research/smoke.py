"""Reproducible virtual-plant adapter smoke and announced-meal reference only."""
import argparse
import hashlib
import importlib.metadata
import json
import math
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean, pstdev
import random

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ("adult", "adolescent", "child")
FIXTURE = 49369219
START = datetime(2024, 1, 1)

def summary(values):
    if not values or any(not math.isfinite(v) or v <= 0 for v in values):
        raise ValueError("missing, nonpositive or nonfinite scored glucose")
    n = len(values)
    return {
        "samples": n,
        "tir_70_180_pct": round(100 * sum(70 <= v <= 180 for v in values) / n, 8),
        "tbr_lt70_pct": round(100 * sum(v < 70 for v in values) / n, 8),
        "tbr_lt54_pct": round(100 * sum(v < 54 for v in values) / n, 8),
        "tar_gt180_pct": round(100 * sum(v > 180 for v in values) / n, 8),
        "cv_pct": round(100 * pstdev(values) / fmean(values), 8),
    }

def make_tape(subject_number, minutes, step_min):
    rng = random.Random(FIXTURE + subject_number)
    tape = {}
    for day in range((minutes + 1439) // 1440):
        for hour, center in ((8, 45), (13, 60), (19, 55)):
            raw = day * 1440 + hour * 60 + rng.randint(-30, 30)
            grams = center + rng.randint(-12, 12)
            at = step_min * (raw // step_min)
            if at < minutes:
                if at in tape:
                    raise ValueError("duplicate meal")
                tape[at] = grams
    return tape

def replay(task):

    from simglucose.controller.basal_bolus_ctrller import BBController
    from simglucose.patient.t1dpatient import T1DPatient
    from simglucose.sensor.cgm import CGMSensor
    from simglucose.actuator.pump import InsulinPump
    from simglucose.simulation.env import T1DSimEnv
    from simglucose.simulation.scenario import Scenario, Action

    # Preserve the named shared tape; controller receives only the announcement
    # at the start of its current interval, never an end-of-step meal diagnostic.
    group, index, duration = task
    name = f"{group}#{index:03}"
    seed = FIXTURE + 1000 * GROUPS.index(group) + index
    cgm = CGMSensor.withName("Dexcom", seed=seed)
    dt = int(cgm.sample_time)
    if dt <= 0 or dt != cgm.sample_time or duration % dt:
        raise ValueError("non-integral simulation grid")
    tape = make_tape(seed, duration, dt)
    class FixedTape(Scenario):
        def reset(self):
            pass
        def get_action(self, timestamp):
            minute = (timestamp - START) // timedelta(minutes=1)
            return Action(tape.get(minute, 0))
    env = T1DSimEnv(T1DPatient.withName(name), cgm,
                    InsulinPump.withName("Insulet"), FixedTape(START))
    policy = BBController()
    result = env.reset()
    observed, latent, timestamps = [], [], []
    stop_reason = None
    for minute in range(0, duration, dt):
        if result.info["time"] != START + timedelta(minutes=minute):
            raise RuntimeError("clock mismatch")
        action = policy.policy(result.observation, result.reward, result.done,
                               sample_time=dt, patient_name=name,
                               meal=tape.get(minute, 0) / dt)
        result = env.step(action)
        obs, bg = float(result.observation.CGM), float(result.info["bg"])
        if not (math.isfinite(obs) and math.isfinite(bg) and obs > 0 and bg > 0):
            stop_reason = "invalid simulated glucose"
            break
        observed.append(obs); latent.append(bg)
        timestamps.append(minute + dt)
        if result.done:
            stop_reason = "simulator extreme-glucose termination"
            break
    series = [[t, round(a, 10), round(b, 10)] for t,a,b in zip(timestamps, observed, latent)]
    digest = hashlib.sha256(json.dumps(series, separators=(",", ":")).encode()).hexdigest()
    tape_digest = hashlib.sha256(json.dumps(sorted(tape.items()), separators=(",", ":")).encode()).hexdigest()
    return {"virtual_profile": name, "requested_minutes": duration,
            "recorded_minutes": len(observed) * dt, "sample_minutes": dt, "seed": seed,
            "stop_reason": stop_reason, "tape_meals": len(tape),
            "tape_sha256": tape_digest, "scored_trace_sha256": digest,
            "cgm": summary(observed) if observed else None,
            "latent_sensor_compartment": summary(latent) if latent else None}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--cohort-reference", action="store_true")
    p.add_argument("--workers", type=int, default=1)
    args = p.parse_args()
    n, mins = (10, 14 * 1440) if args.cohort_reference else (1, 8 * 60)
    tasks = [(g, i, mins) for g in GROUPS for i in range(1, n+1)]
    if args.workers > 1:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            rows = list(pool.map(replay, tasks))
    else:
        rows = [replay(t) for t in tasks]
    data = {"intended_use": "Offline virtual profile reference only; not a dose or efficacy claim",
            "upstream": importlib.metadata.version("simglucose"),
            "arm": "upstream BBController with exact current-interval meal announcements",
            "limitations": ["No candidate MPC, no paired arms, no physiology drift or faults",
                            "Equal-step sample fractions, not continuous first passage estimates",
                            "No selection or tuning from this reference"], "runs": rows}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
