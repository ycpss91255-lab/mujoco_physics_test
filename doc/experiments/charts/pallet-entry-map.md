# Pallet entry map

Both engines sampled 221 rays on a 17 × 13 grid. A ray counts as open when it misses or hits more than 0.20 m behind the nominal entry face. Interior counts exclude the two outermost lateral columns.

| Collider | Open, MuJoCo / Isaac | Misses, MuJoCo / Isaac | Interior open, MuJoCo / Isaac | Matching cells |
|---|---:|---:|---:|---:|
| Bounding cube | 13 / 0 | 13 / 0 | 0 / 0 | 208 |
| Convex hull | 3 / 13 | 3 / 13 | 0 / 0 | 211 |
| Convex decomposition | 50 / 68 | 48 / 67 | 50 / 55 | 203 |

The cube and hull close all 195 interior cells in both engines. Decomposition opens two low fork-entry regions around y = ±0.15 m.

Regenerate the four PNGs from the repository root with Python and Matplotlib. The plots use the committed [MuJoCo results](../../../test/results/pallet-entry-map.json) and [Isaac archive extract](../../../test/isaac_ref/pallet-entry-map.json).

```sh
python -m tools.plot_results test/results/pallet-entry-map.json \
  --isaac test/isaac_ref/pallet-entry-map.json \
  --out-dir doc/experiments/charts
```

- [Entry-face grids](pallet-entry-map.png)
- [Bounding cube open rays by height](pallet-entry-map-boundingCube.png)
- [Convex hull open rays by height](pallet-entry-map-convexHull.png)
- [Convex decomposition open rays by height](pallet-entry-map-convexDecomposition.png)
