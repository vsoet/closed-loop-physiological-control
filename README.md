# Closed-Loop Physiological Control
**Simulation research only. Do not use for dosing, therapy decisions, or device control.** No live CGM, pump protocol, device connector, real patient data, or clinical settings are supported. Every quantity in the native shield is a dimensionless virtual-test fixture. This is not a medical device, regulatory submission, or clinical validation.

## Research question
Do asynchronous, unannounced-meal and sensitivity estimates improve simulated glucose outcomes over a matched nominal controller without increasing low-glucose exposure or breaking verifiable software limits?

## Work in order, not by calendar
1. **Foundation:** versioned simulator contract and hazard traceability, deterministic tests, fault priorities, reproducible simulator reference.
2. **Evaluation baseline:** register paired seeds and 30 virtual subjects × 14 days per arm. Compare oracle announced-meal basal–bolus as a reference upper-information arm; isolate estimator value in matched nominal MPC vs event-aware MPC. Fit no parameters on evaluation tapes.
3. **Candidate evaluation:** build the state/meal/sensitivity estimator, one common MPC and independent shield. Stress faults separately and in combination. Audit pure-native hot loop including worst latency; zero allocations within tested scope is not a deadline guarantee.
4. **Release of research evidence:** publish synthetic/virtual-subject outputs, method, failures and reproducibility checks. Browser demo replays frozen traces only and does not return dose recommendations. A draft evidence report is not a regulator-ready package.

## Foundation artifacts
- `docs/TRACEABILITY_MATRIX.md`: priority-ordered invariants and residual risks.
- `docs/COHORT_PROTOCOL.md`: pairing, endpoints, fault injection and next gates.
- `docs/ESTIMATOR_DESIGN.md`: internal model, irregular-time inference and falsification plan.
- `cpp/`: standalone C++17 simulator-contract shield and tests, optional pybind11 binding. Not an MPC solver. The shield returns an explicit reason code for blocked, accepted or fallback evaluation. The upstream replay records early termination separately.
- `research/smoke.py`: adapter smoke replay of the installed upstream simulator (not a cohort efficacy comparison).
- `research/meal_kernel.py`: exact two-stage virtual meal-jump propagation reference. Not a detector or a dose calculator.

## Reproduce
```sh
cmake -S cpp -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
python -m pip install -r requirements-sim.txt
python research/smoke.py --out results/simulator_smoke.json
python -m unittest discover -s tests -v
```
Optional binding: configure with `-DCLPC_PYTHON=ON` and an installed pybind11. Eigen is not yet needed by the scalar shield; the future matrix solver must be audited with Eigen's runtime guard plus a whole-heap guard in optimized, non-elided tests. No latency claim in this checkpoint.

After installing the lock with Python 3.12 and installing CMake, run the complete
foundation check with `CLPC_PYTHON=1 bash scripts/verify-foundation.sh`. The
byte-for-byte simulation check is registered on Linux/x86-64 with the pinned
dependencies. Cross-platform numeric replay has not been tested. Remove
`CLPC_PYTHON=1` to check the build without the optional Python binding.

For the longer **announced-meal reference only** (not the paired evaluation):
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python research/smoke.py --cohort-reference --workers 8 --out results/announced_reference.json
python research/summarize_reference.py results/announced_reference.json
```
The reference uses pre-generated jittered virtual meal times and exact current
meal announcements. It does not simulate time-varying sensitivity or evaluate
unannounced-meal MPC. Its scores are descriptive simulator outputs, not
recommendations or evidence of a clinical benefit.
