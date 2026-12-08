# Foundation verification

- Linux/x86-64, GCC 14.2.0, Python 3.12.16, CMake 3.31.6, pybind11 2.13.6, simglucose 0.2.11.
- Six Release-mode CTest cases and six Python metric, tape and meal-kernel tests passed. Two optional-binding checks matched native normal and low-latch behavior.
- Independent rerun reproduced the registered three-profile, eight-hour simulator smoke JSON byte-for-byte. The smoke set exercises the upstream simulator adapter, not the new shield acting on a glucose model.
- Scope not yet verified: asynchronous timestamp ingestion and estimator, meal detection, pump/ledger integration, MPC feasibility/time bound, adversarial physiology, paired efficacy and full solver allocation behavior.
- No device integration or clinical validation. Do not use these fixtures to decide, recommend or deliver treatment.
