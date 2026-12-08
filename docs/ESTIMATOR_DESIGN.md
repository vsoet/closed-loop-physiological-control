# State-estimator design · not yet a verified controller

The candidate detects **glycemic disturbances consistent with meals**, not actual intake. It uses only virtual CGM, confirmed virtual input history, and a predeclared time-of-day prior. A noisy rise can also be caused by lower insulin sensitivity, sensor drift or other unmodeled disturbances. The comparison must measure that confusion, not just recall on meals.

A minimal internal state is `(g, i_1, i_2, m_1, m_2, s, b)`: centered glucose, two delayed input-action states, two meal-appearance states, log relative sensitivity, and sensor bias. A candidate local continuous model is

```text
di1/dt = -ki1*i1 + confirmed_virtual_input
di2/dt =  ki1*i1 - ki2*i2
dm1/dt = -km1*m1 + compound_virtual_meal_jumps
dm2/dt =  km1*m1 - km2*m2
dg/dt  = -kg*g - exp(s)*ki2*i2 + km2*m2 + process_noise
ds/dt  = -ks*(s - circadian_prior(t)) + process_noise
db/dt  = -kb*b + process_noise
y_k    = baseline + g(t_k) + b(t_k) + observation_noise
```

The experimental coefficients and profile calibration are deliberately not set here. The three linear chains conditional on frozen sensitivity admit exact at-gap propagation with a matrix exponential; inside longer gaps substep the nonlinear/log-sensitivity coupling and assess the substep error independently. Use a Van Loan covariance for each locally linearized interval. A jump at a sampled time propagates through the meal-appearance chain for the remainder of that interval; do not put all events at the CGM timestamp. For a deterministic meal-jump hazard function, the event count over an interval has Poisson mean equal to the integrated hazard, and event times conditional on the count have density proportional to that hazard. Exogenous CGM packet timestamps do not identify meals: do not add a meal observation likelihood based on CGM packet arrival or absence.

## First estimator comparison
1. Compare an ordinary no-meal Kalman-style estimator, a marks-only meal filter, and the full meal/sensitivity candidate on identical simulated input tapes. Add oracle meal timing as a diagnostic, not a contender.
2. Assimilate only available, chronological, timestamp-valid samples; no interpolating across gaps before filtering. Roll the hidden jump prior forward during blackout, keep uncertainty, and do not interpret the lack of an observation as evidence that no meal happened.
3. Use separate likelihood and synthetic truth traces. Report detection delay alongside missed-meal rate, false alarms per virtual day, and uncertainty coverage. Preregister one-to-one event matching, cutoff, refractory interval, and handling of midnight/startup.
4. Challenge transfer with matched glucose-lookalikes: isolated sensitivity changes, sensor drift, dropout after a meal, and combined perturbations. Compare observed-information ablations; examine numerical conditioning of the local observation sensitivity matrix.
5. Establish Python numerical reference before porting the update to C++17. Check seeded draw tapes, extreme log weights, normalized probabilities, moment and constraint parity, boundary decision agreement, latency and allocations independently. No "real-time" assertion from a median.

Only after this open-loop gate should the full closed-loop comparison be run. The candidate is not intended to identify or treat a patient's physiological state.
