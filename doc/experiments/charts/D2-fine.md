# D2 fine-timestep carry

The sweep uses the archived 0.004166667 s timestep and four stiffnesses. MuJoCo uses feed-forward in every lane. An ideal level carrier moving at the commanded acceleration of 0.75 m/s² should retain the cargo without slip because the Coulomb limit is 4.905 m/s². The delivery check uses a strict 1 mm absolute final-lag tolerance. Positive lag places the cargo behind the carrier.

The MuJoCo lane at 10⁷ N/m reset after a solver warning and launched its cargo. The charts omit its tracking error and lag. The result JSON retains its raw values and marks the payload as lost.

![Peak carrier tracking error by stiffness](D2-fine-tracking.png)

![Signed final cargo lag by stiffness](D2-fine-lag.png)

Regenerate both charts from the repository root with Matplotlib installed.

```sh
python tools/plot_results.py test/results/D2-fine.json --isaac test/isaac_ref/D2-l25-carry-finedt.json --out-dir doc/experiments/charts
```

[MuJoCo measurements](../../../test/results/D2-fine.json) · [Isaac 6.0.1 archive](https://github.com/ycpss91255-lab/isaac_physics_test/blob/bb43a85bc0a900540d59d8c2e39f1869e8986bb9/test/.l25-dynamic-carry-finedt.json)
