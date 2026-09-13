# G4 frozen candidate roster

Nine candidates (budget <=12), no primary-OOS selection:
- `A1` (A_additive): pooled monotone risk and coverage
- `A2` (A_additive): A1 plus velocity and acceleration
- `A3` (A_additive): A2 plus bounded risk-dispersion interaction
- `B1` (B_multitask_hazard): ridge composite DD20/DD60/DD120 head
- `B2` (B_multitask_hazard): B1 with causal slope interface
- `B3` (B_multitask_hazard): B2 with rank-calibrated shared hazard
- `C1` (C_dynamic_latent): EWMA-10 latent state of A3 hazard
- `C2` (C_dynamic_latent): EWMA-10 latent state of B2 hazard
- `C3` (C_dynamic_latent): fast-5/slow-20 synchronized latent state

All models use the same 12-item causal interface, training-only robust scaling, and train-only 10th-percentile safety warning threshold.
