# D2 fine-timestep carry

MuJoCo 3.12.0 replayed the archived 0.004166667 s triangular carry profile with feed-forward enabled at all four stiffnesses. A 1 kg carrier moves a 1 kg cargo over 4.68750075 m with a friction coefficient of 0.5. The sweep uses 240 warmup, 1,200 motion, and 480 settle steps.

The archive convention compares the measured post-step carrier pose at t+dt with the position command at t. The MuJoCo carrier closely follows the command for t+dt, so the archive-convention error is close to one tick of peak travel, 7.8125 mm. The same-instant metric compares the measured pose with the command for t+dt. Isaac's archive supplies only the archive-convention values.

Peak in-transit displacement is the largest absolute change in cargo x minus carrier x from motion start to motion end. The commanded acceleration of 0.75 m/s² is below the ideal Coulomb limit of 4.905 m/s², yet cargo moves relative to the carrier in every stable MuJoCo lane. Isaac's archived `delivery_ok` requires final cargo height above 0.45 m and absolute final lag strictly below 10 mm. The three stable MuJoCo lanes pass that same rule. The MuJoCo regression check uses a 1 mm tolerance to flag departures from near-zero final lag. The first two lanes meet it after excursions of 6.46 and 20.53 mm. At 1,000,000 N/m, the cargo's 5.154 mm lead passes the archive rule and fails the regression check. Positive final lag places the cargo behind the carrier. [Isaac grading source](https://github.com/ycpss91255-lab/isaac_physics_test/blob/bb43a85bc0a900540d59d8c2e39f1869e8986bb9/src/script/exp_l25_dynamic_interaction.py#L837)

MuJoCo feeds v(t+dt) for implicitfast damping. Isaac feeds v(t). Changing just the velocity sample to v(t) at 1,000,000 N/m shifts final lag from −5.154 mm to −29.859 mm. The archive-convention tracking peak stays near one tick at 7.808 mm, and the same-instant peak is 0.013 mm.

At 10,000,000 N/m, the MuJoCo solver warned and reset and the cargo finished at 271.397 m elevation. The JSON preserves raw diagnostics and marks retention and delivery false. The charts omit the unstable MuJoCo point. The driver exits zero when the 1 mm regression verdicts match the measured baseline pattern (Pass, Pass, Fail, N/A) and exits nonzero when any verdict changes.

| Stiffness (N/m) | MuJoCo archive-convention peak (mm) | Isaac archive-convention peak (mm) | MuJoCo same-instant peak (mm) | MuJoCo peak cargo excursion (mm) | MuJoCo final lag (mm) | Isaac final lag (mm) | Cargo retained (MuJoCo / Isaac) | MuJoCo regression grade (1 mm) | Isaac archived `delivery_ok` (10 mm) | MuJoCo archive verdict (10 mm) |
|---:|---:|---:|---:|---:|---:|---:|:---:|:---:|:---:|:---:|
| 10,000 | 7.808 | 3.881 | 0.138 | 6.46 | +5.09646e-08 | -0.001 | Yes / Yes | Pass | true | Pass |
| 100,000 | 7.804 | 3.627 | 0.018 | 20.53 | -1.17512e-05 | +18.700 | Yes / Yes | Pass | false | Pass |
| 1,000,000 | 7.801 | 2.893 | 0.012 | 32.08 | -5.15447 | +151.482 | Yes / Yes | Fail | false | Pass |
| 10,000,000 | Unstable | 1.181 | — | — | — | +243.720 | No / Yes | N/A | false | N/A |

![Peak carrier tracking error by stiffness](D2-fine-tracking.png)

![Signed final cargo lag by stiffness](D2-fine-lag.png)

![Peak in-transit cargo displacement by stiffness](D2-fine-slip.png)

The result records the exact simulation source commit `13e614efe93e` and the MuJoCo image ID `sha256:d238b47fe07d1fc15b350235ddb7b48ce00ae233c83e85a5fb01daf7a412d939`. The evidence commit adds the generated files to that source. The run used native MuJoCo without ROS 2.

Regenerate the charts from the repository root with Matplotlib installed.

```sh
python tools/plot_results.py test/results/D2-fine.json --isaac test/isaac_ref/D2-l25-carry-finedt.json --out-dir doc/experiments/charts
```

[MuJoCo measurements](../../../test/results/D2-fine.json) · [Isaac 6.0.1 archive](https://github.com/ycpss91255-lab/isaac_physics_test/blob/bb43a85bc0a900540d59d8c2e39f1869e8986bb9/test/.l25-dynamic-carry-finedt.json)
