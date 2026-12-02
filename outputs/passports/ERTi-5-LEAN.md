# Computational materials passport: ERTi-5-LEAN

Spec ERTi-5 | compliant: **yes**

## Chemistry (wt%)

| Al | V | Fe | O | C | N | H |
|---|---|---|---|---|---|---|
| 6.125 | 4.000 | 0.000 | 0.120 | 0.000 | 0.000 | 0.000 |

## Descriptors

- Al equivalent: 7.33
- Mo equivalent: 2.68
- O equivalent: 0.120 wt%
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
  "generated_utc": "2026-12-01T03:57:46+00:00",
  "models": [
    "empirical descriptors (descriptors.py)",
    "Rosenthal point-source melt pool (meltpool.py)"
  ]
}
```
