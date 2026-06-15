# Appendix C - Deterministic Computational Results

Status: generated from saved fixtures and result files by `python3 sweep.py`.

Seed: `20260612`. Semiprimes per cell: `40`. Random-null repeats: `200`. Ratio cap: `3`.

The benchmark cells are factor-size bands, not direct `N` bands. Each semiprime is formed from deterministic prime factors in the named band; the resulting `N` is approximately the square of the factor size.

## Corridor Sets

| den_max | corridors | ad range | K_SB range |
| --- | ---: | ---: | ---: |
| 12 | 92 | 1..384 | 0.994693506300..0.999990882567 |
| 30 | 556 | 1..2580 | 0.994693506300..0.999999463101 |
| 60 | 2204 | 1..10560 | 0.994693506300..1.000000279125 |

## Test A - Corridor Scan Factorization

Corridors are ordered by `ad` descending, equivalent to `P_SB` descending.

| factor band | gap | solved | corridor median trials | Fermat median trials | Fermat timeouts |
| --- | --- | ---: | ---: | ---: | ---: |
| factors_1e6_1e7 | balanced | 2/40 | 2087.0 | 54.5 | 0 |
| factors_1e6_1e7 | moderate | 2/40 | 1965.5 | 5126.5 | 0 |
| factors_1e6_1e7 | random | 0/40 | NA | 44784.0 | 21 |
| factors_1e9_1e10 | balanced | 0/40 | NA | 31396.0 | 8 |
| factors_1e9_1e10 | moderate | 0/40 | NA | NA | 40 |
| factors_1e9_1e10 | random | 0/40 | NA | 13794.0 | 39 |
| factors_1e12_1e13 | balanced | 0/40 | NA | 114439.5 | 38 |
| factors_1e12_1e13 | moderate | 0/40 | NA | NA | 40 |
| factors_1e12_1e13 | random | 0/40 | NA | NA | 40 |

## Test B - Ordering Value

Scores are mean rank positions of a best corridor. Lower is better. The null column is the repeated deterministic random-order mean with a 95% interval.

| factor band | gap | den | null mean [95%] | ad/P_SB | K_SB | depth asc | depth desc |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| factors_1e6_1e7 | balanced | 12 | 46.4 [38.1, 55.3] | 75.0 | 46.0 | 57.0 | 45.0 |
| factors_1e6_1e7 | balanced | 30 | 277.6 [227.1, 330.2] | 505.0 | 243.0 | 307.0 | 277.0 |
| factors_1e6_1e7 | balanced | 60 | 1096.6 [891.9, 1324.3] | 2086.3 | 925.6 | 1126.0 | 1129.5 |
| factors_1e6_1e7 | moderate | 12 | 46.5 [38.0, 54.2] | 78.0 | 36.0 | 36.8 | 60.2 |
| factors_1e6_1e7 | moderate | 30 | 274.5 [228.8, 318.7] | 408.6 | 270.8 | 217.9 | 341.2 |
| factors_1e6_1e7 | moderate | 60 | 1103.7 [916.2, 1268.6] | 1387.8 | 1396.9 | 1071.7 | 1132.7 |
| factors_1e6_1e7 | random | 12 | 46.4 [38.6, 55.4] | 32.3 | 66.2 | 65.2 | 28.5 |
| factors_1e6_1e7 | random | 30 | 276.8 [218.1, 322.7] | 194.1 | 396.8 | 392.1 | 166.8 |
| factors_1e6_1e7 | random | 60 | 1097.7 [883.6, 1274.6] | 661.5 | 1653.8 | 1682.9 | 524.7 |
| factors_1e9_1e10 | balanced | 12 | 46.6 [38.5, 55.0] | 75.0 | 46.0 | 57.0 | 45.0 |
| factors_1e9_1e10 | balanced | 30 | 280.1 [236.9, 326.3] | 505.0 | 243.0 | 307.0 | 277.0 |
| factors_1e9_1e10 | balanced | 60 | 1096.2 [873.0, 1278.4] | 2085.7 | 927.8 | 1135.0 | 1123.8 |
| factors_1e9_1e10 | moderate | 12 | 46.5 [38.7, 55.1] | 76.2 | 36.9 | 37.1 | 59.2 |
| factors_1e9_1e10 | moderate | 30 | 279.4 [223.5, 325.2] | 414.4 | 260.0 | 221.1 | 338.3 |
| factors_1e9_1e10 | moderate | 60 | 1101.6 [899.5, 1310.3] | 1294.0 | 1440.5 | 1183.9 | 1020.4 |
| factors_1e9_1e10 | random | 12 | 46.2 [39.8, 53.4] | 38.5 | 61.3 | 62.7 | 31.6 |
| factors_1e9_1e10 | random | 30 | 278.7 [234.2, 325.2] | 260.0 | 331.6 | 326.3 | 232.2 |
| factors_1e9_1e10 | random | 60 | 1105.0 [902.4, 1298.9] | 976.5 | 1328.7 | 1357.3 | 851.7 |
| factors_1e12_1e13 | balanced | 12 | 46.2 [38.1, 54.9] | 75.0 | 46.0 | 57.0 | 45.0 |
| factors_1e12_1e13 | balanced | 30 | 279.5 [231.0, 326.8] | 505.0 | 243.0 | 307.0 | 277.0 |
| factors_1e12_1e13 | balanced | 60 | 1104.4 [902.8, 1270.4] | 2086.0 | 926.9 | 1130.4 | 1126.5 |
| factors_1e12_1e13 | moderate | 12 | 46.4 [38.8, 54.4] | 77.8 | 36.4 | 37.8 | 59.8 |
| factors_1e12_1e13 | moderate | 30 | 279.2 [226.7, 326.6] | 411.3 | 264.7 | 234.8 | 326.6 |
| factors_1e12_1e13 | moderate | 60 | 1103.3 [912.1, 1284.5] | 1395.8 | 1319.6 | 1096.1 | 1110.9 |
| factors_1e12_1e13 | random | 12 | 46.6 [38.7, 54.0] | 44.0 | 54.1 | 53.7 | 40.3 |
| factors_1e12_1e13 | random | 30 | 281.3 [235.7, 332.6] | 214.1 | 372.6 | 376.3 | 182.6 |
| factors_1e12_1e13 | random | 60 | 1103.1 [900.3, 1297.0] | 986.2 | 1355.4 | 1288.6 | 915.5 |

## Interpretation

The deterministic pass preserves the v0.1.1 conclusion: the corridor-curvature layer has no demonstrated factorization value. `P_SB` remains only a monotone transform of `ad`, and `K_SB` remains a fixed corridor ordering independent of `N`. Any isolated ordering win against the null is therefore a benchmark signal to explain, not proof strength.

The v0.2 contribution is reproducibility: fixed semiprime fixtures, repeated null comparisons, machine-readable results, and a generated Appendix C.
