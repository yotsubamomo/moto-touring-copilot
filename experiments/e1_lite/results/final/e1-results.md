# E1 Lite results

- data_origin: `real`
- freeze manifest: `FM-20261120-01`, SHA-256 (rule T) `5fe7160ca460a2ff58b1ac3eee4e8e7ebe3d27b4bc39e7c1dc7f93c9947b829c`, created_at `2026-11-20T12:51:35+08:00`
- analysis plan: `E1-AP-v1`
- research pace table: `research-01`, `curv-tercile-70-215`, min_segments 30, method `median_unweighted`, 16 trips
- holdout archive SHA-256: `d0c0b9f7e6545f2e3f3ff5112bcfed9ebfee072f9fecd533be0558d77f0145fa`
- route snapshots used: none

## Notes

- A trip is the recorded range of one GPX file after trimming. Moving time is moving_time_s; ride time within the recorded range is moving_time_s plus short_stop_time_s. Long stops are not included, and neither time is the door-to-door total elapsed time (AP-2).
- Only timed segments are compared. Suspect and invalid segments are left out of the prediction and of the actual time alike, with nothing filled in or scaled up (AP-3, CL-E1-8).
- Every model is compared on the same trips; trips and segments that are not compared are listed with their counts and reasons, and nothing is filled in (AP-6).
- A cell with fewer than 3 trips lists only its counts: no MAE, MAPE or mean signed error, and no conclusion (AP-9; for the routing-engine column the trips are the trips with a compared segment, CL-E1-17).
- The conservative estimate (actual ride time within the M1 ride prediction times one plus margin_coeff) is a descriptive setting: it is not P90, not any percentile, and it has no coverage guarantee (AP-7).
- The AP-7 mark follows SPEC-E1 CL-E1-9: in the plan E1-AP-v1, the words that by construction at most two trips fall outside presuppose margin_basis loo_rule, and they are not a guarantee on the number of trips (R-23-10).
- Familiar means an overlap of at least 50 percent with the reference trips (AP-8), as a whole percentage with the fraction dropped (CL-E1-15). The 100 m, 50 m, 3 samples and 50 percent are heuristic thresholds set before any result, not validated; familiarity is a descriptive split.
- The routing-engine time does not represent Google Maps or general navigation, and the routing-engine column is not a whole-trip comparison: it covers only segments between public landmarks (RE-1 to RE-8). It makes no claim that the personal pace is more accurate than any navigation service.
- Engine time and M1 are each set against the actual moving time and the actual ride time, side by side; neither is claimed to be the definition that matches the engine time (RE-8). A stop that crosses the end of a sub-track counts only inside it, a known approximation (RE-6). The 300 m, 2 km, 15 km, 120 m and 95 percent of RE-2 to RE-5 are heuristic thresholds set before any result, not validated.
- H1 is judged only on the pace trips' leave-one-trip-out, moving time, group C2+C3. The pace trips' numbers are development numbers, not a prior prediction; holdout results are descriptive only and do not judge H1 (AP-10).
- A part that was not run is marked NOT RUN; it is not a result.

## Pace trips, leave one trip out

#### Layer `all`

- trips: 16; compared: 16; not compared: 0 (reasons: none)
- excluded segments of the compared trips: 186; median share of the trimmed length excluded: 0.087

| comparison | group | trips | model | MAE (min) | MAPE (%) | mean signed error (%) | optimistic trips |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| moving | all | 16 | M1 | 6.20 | 8.31 | -4.54 | 11 |
| moving | all | 16 | B0 | 12.63 | 17.75 | 2.53 | 10 |
| moving | C1 | 14 | M1 | 3.49 | 20.28 | -16.02 | 10 |
| moving | C1 | 14 | B0 | 7.90 | 25.87 | 21.36 | 2 |
| moving | C2+C3 | 16 | M1 | 4.28 | 9.97 | -0.33 | 9 |
| moving | C2+C3 | 16 | B0 | 8.23 | 14.56 | -6.94 | 14 |
| moving | C2 | 15 | M1 | 2.10 | 10.70 | 1.81 | 7 |
| moving | C2 | 15 | B0 | 1.98 | 10.40 | 2.93 | 6 |
| moving | C3 | 15 | M1 | 3.19 | 10.62 | 0.87 | 7 |
| moving | C3 | 15 | B0 | 7.70 | 20.03 | -19.24 | 14 |
| ride | all | 16 | M1 | 8.32 | 9.49 | -3.74 | 10 |
| ride | all | 16 | B1 | 12.81 | 17.22 | 5.02 | 10 |
| ride | all | 16 | R | 13.61 | 17.57 | 1.83 | 11 |
| ride | C1 | 14 | M1 | 5.42 | 23.07 | -14.86 | 9 |
| ride | C1 | 14 | B1 | 10.87 | 32.47 | 25.46 | 2 |
| ride | C1 | 14 | R | 10.06 | 29.32 | 21.65 | 4 |
| ride | C2+C3 | 16 | M1 | 6.28 | 15.98 | 1.43 | 8 |
| ride | C2+C3 | 16 | B1 | 7.63 | 16.58 | -5.11 | 11 |
| ride | C2+C3 | 16 | R | 8.98 | 17.71 | -7.99 | 13 |
| ride | C2 | 15 | M1 | 4.47 | 21.77 | 7.31 | 6 |
| ride | C2 | 15 | B1 | 4.26 | 19.96 | 2.88 | 7 |
| ride | C2 | 15 | R | 4.60 | 19.68 | -0.28 | 10 |
| ride | C3 | 15 | M1 | 2.57 | 12.68 | -2.49 | 6 |
| ride | C3 | 15 | B1 | 5.07 | 17.01 | -13.09 | 13 |
| ride | C3 | 15 | R | 5.86 | 18.79 | -15.71 | 13 |

#### Layer `familiar`

- trips: 8; compared: 8; not compared: 0 (reasons: none)
- excluded segments of the compared trips: 107; median share of the trimmed length excluded: 0.093

| comparison | group | trips | model | MAE (min) | MAPE (%) | mean signed error (%) | optimistic trips |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| moving | all | 8 | M1 | 3.15 | 5.29 | 0.21 | 4 |
| moving | all | 8 | B0 | 9.41 | 15.14 | 10.17 | 5 |
| moving | C1 | 8 | M1 | 2.67 | 19.87 | -15.35 | 6 |
| moving | C1 | 8 | B0 | 8.05 | 23.90 | 22.39 | 1 |
| moving | C2+C3 | 8 | M1 | 2.25 | 10.22 | 7.61 | 3 |
| moving | C2+C3 | 8 | B0 | 3.10 | 11.66 | 2.33 | 7 |
| moving | C2 | 8 | M1 | 1.52 | 10.27 | 6.06 | 3 |
| moving | C2 | 8 | B0 | 1.44 | 10.46 | 7.51 | 3 |
| moving | C3 | 7 | M1 | 1.96 | 8.23 | 3.14 | 2 |
| moving | C3 | 7 | B0 | 3.54 | 17.50 | -17.50 | 7 |
| ride | all | 8 | M1 | 4.59 | 6.14 | 1.22 | 4 |
| ride | all | 8 | B1 | 11.40 | 16.36 | 12.60 | 4 |
| ride | all | 8 | R | 11.50 | 16.12 | 9.17 | 5 |
| ride | C1 | 8 | M1 | 3.67 | 20.65 | -12.50 | 5 |
| ride | C1 | 8 | B1 | 10.64 | 29.03 | 29.03 | 0 |
| ride | C1 | 8 | R | 9.63 | 25.29 | 25.12 | 2 |
| ride | C2+C3 | 8 | M1 | 4.19 | 19.05 | 10.82 | 3 |
| ride | C2+C3 | 8 | B1 | 3.18 | 16.86 | 4.47 | 5 |
| ride | C2+C3 | 8 | R | 4.66 | 17.99 | 1.29 | 7 |
| ride | C2 | 8 | M1 | 3.20 | 20.59 | 10.80 | 4 |
| ride | C2 | 8 | B1 | 2.91 | 19.34 | 6.34 | 4 |
| ride | C2 | 8 | R | 3.43 | 19.64 | 3.09 | 6 |
| ride | C3 | 7 | M1 | 1.50 | 6.01 | 2.25 | 2 |
| ride | C3 | 7 | B1 | 2.21 | 10.49 | -8.64 | 6 |
| ride | C3 | 7 | R | 2.63 | 12.37 | -11.41 | 6 |

#### Layer `unfamiliar`

- trips: 8; compared: 8; not compared: 0 (reasons: none)
- excluded segments of the compared trips: 79; median share of the trimmed length excluded: 0.077

| comparison | group | trips | model | MAE (min) | MAPE (%) | mean signed error (%) | optimistic trips |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| moving | all | 8 | M1 | 9.25 | 11.33 | -9.28 | 7 |
| moving | all | 8 | B0 | 15.85 | 20.37 | -5.10 | 5 |
| moving | C1 | 6 | M1 | 4.59 | 20.83 | -16.92 | 4 |
| moving | C1 | 6 | B0 | 7.70 | 28.49 | 19.99 | 1 |
| moving | C2+C3 | 8 | M1 | 6.31 | 9.72 | -8.28 | 6 |
| moving | C2+C3 | 8 | B0 | 13.36 | 17.46 | -16.20 | 7 |
| moving | C2 | 7 | M1 | 2.75 | 11.19 | -3.06 | 4 |
| moving | C2 | 7 | B0 | 2.60 | 10.34 | -2.31 | 3 |
| moving | C3 | 8 | M1 | 4.26 | 12.71 | -1.11 | 5 |
| moving | C3 | 8 | B0 | 11.34 | 22.25 | -20.75 | 7 |
| ride | all | 8 | M1 | 12.06 | 12.84 | -8.71 | 6 |
| ride | all | 8 | B1 | 14.21 | 18.08 | -2.56 | 6 |
| ride | all | 8 | R | 15.72 | 19.02 | -5.51 | 6 |
| ride | C1 | 6 | M1 | 7.75 | 26.29 | -18.02 | 4 |
| ride | C1 | 6 | B1 | 11.17 | 37.05 | 20.70 | 2 |
| ride | C1 | 6 | R | 10.64 | 34.69 | 17.04 | 2 |
| ride | C2+C3 | 8 | M1 | 8.36 | 12.91 | -7.95 | 5 |
| ride | C2+C3 | 8 | B1 | 12.08 | 16.31 | -14.69 | 6 |
| ride | C2+C3 | 8 | R | 13.30 | 17.43 | -17.26 | 6 |
| ride | C2 | 7 | M1 | 5.92 | 23.11 | 3.32 | 2 |
| ride | C2 | 7 | B1 | 5.81 | 20.68 | -1.08 | 3 |
| ride | C2 | 7 | R | 5.93 | 19.72 | -4.14 | 4 |
| ride | C3 | 8 | M1 | 3.50 | 18.52 | -6.63 | 4 |
| ride | C3 | 8 | B1 | 7.58 | 22.71 | -16.99 | 7 |
| ride | C3 | 8 | R | 8.69 | 24.41 | -19.47 | 7 |

### AP-7 conservative-estimate count

- margin_coeff: 0.20; margin_basis: `loo_rule`
- compared trips: 16; within: 14; by construction: yes
- The research pace table's margin_basis is loo_rule: its margin coefficient was computed by the margin rule from the leave-one-trip-out ride-time residuals of these same pace trips, so this count follows from how the coefficient was built (AP-7, CL-E1-9) and is not an independent check. The rule takes the smallest multiple of 0.05, at least 0.05, for which all but at most two of those trips are within; a trip whose residual sits on the coefficient, within the rule's rounding guard or floating-point error, can fall on either side, so the count is not guaranteed to leave at most two trips outside. Descriptive only; not a percentile, no coverage guarantee.
- The AP-7 mark follows SPEC-E1 CL-E1-9: in the plan E1-AP-v1, the words that by construction at most two trips fall outside presuppose margin_basis loo_rule, and they are not a guarantee on the number of trips (R-23-10).

### H1

- verdict: `supported`; trips: 16 (moving, C2+C3)
- MAPE M1: 9.97 %; MAPE B0: 14.56 %
- Development numbers, not a prior prediction: check C2 previewed these pace trips, and the stop allowance and the ingest fixes were based on them; the holdout trips were contaminated in the M1 Spike. Holdout results are descriptive and do not judge H1 (AP-10).

## Holdout trips

- archive trips: 4; without any derived row: 1

#### Layer `all`

- trips: 3; compared: 3; not compared: 0 (reasons: none)
- excluded segments of the compared trips: 8; median share of the trimmed length excluded: 0.057

| comparison | group | trips | model | MAE (min) | MAPE (%) | mean signed error (%) | optimistic trips |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| moving | all | 3 | M1 | 1.85 | 13.76 | -13.76 | 3 |
| moving | all | 3 | B0 | 2.73 | 23.77 | -3.07 | 2 |
| moving | C1 | 2 | (counts only, AP-9) | - | - | - | - |
| moving | C2+C3 | 3 | M1 | 1.22 | 13.10 | -13.10 | 3 |
| moving | C2+C3 | 3 | B0 | 1.60 | 16.97 | -16.97 | 3 |
| moving | C2 | 3 | M1 | 0.90 | 14.27 | -14.27 | 3 |
| moving | C2 | 3 | B0 | 0.88 | 13.87 | -13.87 | 3 |
| moving | C3 | 2 | (counts only, AP-9) | - | - | - | - |
| ride | all | 3 | M1 | 3.92 | 24.43 | -22.13 | 2 |
| ride | all | 3 | B1 | 5.41 | 37.43 | -9.12 | 2 |
| ride | all | 3 | R | 5.51 | 37.31 | -11.90 | 2 |
| ride | C1 | 2 | (counts only, AP-9) | - | - | - | - |
| ride | C2+C3 | 3 | M1 | 2.94 | 24.81 | -18.77 | 2 |
| ride | C2+C3 | 3 | B1 | 3.39 | 26.03 | -23.45 | 2 |
| ride | C2+C3 | 3 | R | 3.59 | 26.25 | -25.79 | 2 |
| ride | C2 | 3 | M1 | 2.03 | 27.16 | -21.12 | 2 |
| ride | C2 | 3 | B1 | 2.26 | 27.45 | -24.87 | 2 |
| ride | C2 | 3 | R | 2.40 | 27.63 | -27.17 | 2 |
| ride | C3 | 2 | (counts only, AP-9) | - | - | - | - |

#### Layer `familiar`

- trips: 2; compared: 2; not compared: 0 (reasons: none)
- excluded segments: only the trip count is listed (2 trips; AP-9)

| comparison | group | trips | model | MAE (min) | MAPE (%) | mean signed error (%) | optimistic trips |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| moving | all | 2 | (counts only, AP-9) | - | - | - | - |
| moving | C1 | 2 | (counts only, AP-9) | - | - | - | - |
| moving | C2+C3 | 2 | (counts only, AP-9) | - | - | - | - |
| moving | C2 | 2 | (counts only, AP-9) | - | - | - | - |
| moving | C3 | 1 | (counts only, AP-9) | - | - | - | - |
| ride | all | 2 | (counts only, AP-9) | - | - | - | - |
| ride | C1 | 2 | (counts only, AP-9) | - | - | - | - |
| ride | C2+C3 | 2 | (counts only, AP-9) | - | - | - | - |
| ride | C2 | 2 | (counts only, AP-9) | - | - | - | - |
| ride | C3 | 1 | (counts only, AP-9) | - | - | - | - |

#### Layer `unfamiliar`

- trips: 1; compared: 1; not compared: 0 (reasons: none)
- excluded segments: only the trip count is listed (1 trips; AP-9)

| comparison | group | trips | model | MAE (min) | MAPE (%) | mean signed error (%) | optimistic trips |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| moving | all | 1 | (counts only, AP-9) | - | - | - | - |
| moving | C1 | 0 | (counts only, AP-9) | - | - | - | - |
| moving | C2+C3 | 1 | (counts only, AP-9) | - | - | - | - |
| moving | C2 | 1 | (counts only, AP-9) | - | - | - | - |
| moving | C3 | 1 | (counts only, AP-9) | - | - | - | - |
| ride | all | 1 | (counts only, AP-9) | - | - | - | - |
| ride | C1 | 0 | (counts only, AP-9) | - | - | - | - |
| ride | C2+C3 | 1 | (counts only, AP-9) | - | - | - | - |
| ride | C2 | 1 | (counts only, AP-9) | - | - | - | - |
| ride | C3 | 1 | (counts only, AP-9) | - | - | - | - |

### AP-7 conservative-estimate count

- margin_coeff: 0.20; margin_basis: `loo_rule`
- compared trips: 3; within: 1; by construction: no
- Descriptive only (AP-7); not a percentile, no coverage guarantee.
- The AP-7 mark follows SPEC-E1 CL-E1-9: in the plan E1-AP-v1, the words that by construction at most two trips fall outside presuppose margin_basis loo_rule, and they are not a guarantee on the number of trips (R-23-10).

## Routing-engine column

- not compared: the landmark coordinates were not provided at the freeze (landmarks: null)
