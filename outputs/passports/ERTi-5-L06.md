# Computational materials passport: ERTi-5-L06

Spec ERTi-5 | compliant: **yes**

## Chemistry (wt%)

| Al | V | Fe | O | C | N | H |
|---|---|---|---|---|---|---|
| 5.764 | 4.064 | 0.031 | 0.191 | 0.035 | 0.002 | 0.003 |

## Descriptors

- Al equivalent: 8.06
- Mo equivalent: 2.81
- O equivalent: 0.217 wt%
- Beta transus (empirical): 979 C

## CALPHAD: not_computed (no TDB database configured)

## Predicted solidification across process windows

Melt-pool properties: nominal Ti-6Al-4V (data/ti64_thermophysical.json)

| Process | G (K/mm) | Cooling rate (K/s) | G/R (K s/mm^2) | Pool length (mm) |
|---|---|---|---|---|
| laser_wire | 298.1 to 1192.4 | 596 to 11924 | 29.81 to 596.21 | 2.0 to 8.3 |
| wire_arc | 92.7 to 278.2 | 278 to 2782 | 9.27 to 92.74 | 7.1 to 21.6 |

## Strength prediction: not_computed (no surrogate trained on real tensile data yet)

## Provenance

```
{
  "package": "discovium-wire 0.1.0",
  "git": "54c6cc8",
  "generated_utc": "2026-12-01T03:57:44+00:00",
  "models": [
    "empirical descriptors (descriptors.py)",
    "Rosenthal point-source melt pool (meltpool.py)"
  ]
}
```
