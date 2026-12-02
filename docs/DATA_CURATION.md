# Compiling the real tensile dataset

The replay needs measured as-deposited (or stated heat-treated) Ti-6Al-4V DED
tensile results, one row per coupon or per reported mean with its n.

Template: `data/tensile_template.csv`. Save the compiled file as
`data/ti64_ded_tensile.csv` and set `DATA_CSV` in notebook 02.

Rules:

1. Every row carries `source_doi` and the table or figure it came from.
2. Process parameters exactly as reported. If power or speed is not reported,
   leave it blank: the row is then dropped from the replay, not filled in.
3. Record wire chemistry if the paper gives it; otherwise leave blank and note
   the wire spec.
4. Keep heat treatment, orientation and test temperature. Do not mix
   conditions in one replay; filter to one condition per run.
5. Digitised values from plots are allowed but note `digitised` in `notes`.

Target: at least 150 rows across laser-wire and wire-arc DED. Search terms:
"Ti-6Al-4V wire arc additive manufacturing tensile", "laser wire DED Ti-6Al-4V
mechanical properties", "WAAM Ti-6Al-4V oxygen", plus NASA, Navy and AFRL
technical reports.

## Status and lessons from the first pass (1 December 2026)

`data/ti64_ded_tensile_seed.csv` has 5 rows from three open-access papers
(WAAM CMT, plasma-arc WAAM, EB-wire). Only values printed in the text were
transcribed; image-only tables were left blank.

What blocks a usable set:

- Most papers give yield strength OR process parameters per build, rarely both,
  and almost never per coupon.
- Many tables are images, and several hosts block automated reading.
- Wire oxygen is usually not reported.

Recommended route instead of literature alone: ask the university partner
(UTK or Ohio State) for coupon-level DED Ti-6Al-4V tensile data with process
logs. Even 40 to 80 coupons from one machine is a better replay test than
200 literature means, because it is what a qualification campaign looks like.

## Second pass (1 December 2026)

Seed file now: 29 rows from 10 open-access sources (WAAM/CMT, GTAW, plasma
arc, PTA, laser-wire, EB-wire). 22 rows have yield strength; only 13 have
yield strength, power and travel speed together (3 papers). Every row cites
its table or section; values were taken from text or text tables only, never
read off plots.

Most useful for the topic:

- **Bermingham et al. 2018 (10.1016/j.jmatprotec.2018.03.014):** five shielding
  conditions with measured deposit oxygen (0.06 to 0.10 wt%) and yield
  strength. Over this narrow range yield barely moves (764 to 776 MPa).
- **Caballero et al. 2019 (10.1089/3dp.2017.0144):** chamber O2 100 vs
  4000 ppm raises proof strength by about 24 to 36 MPa at fixed parameters.
- **Syed et al. 2021 (10.1016/j.ijfatigue.2021.106268):** deposition strategy
  and orientation change yield by up to 100 MPa at identical arc settings,
  i.e. scatter from build path rivals chemistry.

Sources checked with nothing usable (plots only, powder process, or no
tensile tests): NASA TM-2006-214284 and four other NTRS EBF3 reports,
OSTI 2004449 (Sandia, plots only), Caiazzo 2018, Tolvanen 2024 (welds),
Gierth 2023 (no tensile values in text). Blocked to automated reading:
PMC7435555, TUM mediatum 1763695, a Cranfield repository copy.

Worth a human pass (tables are images or behind the article text):
Wu et al. 2017 (10.3390/ma10070749, per-block values in Fig. 10), Halisch
et al. 2023 (10.1007/s00170-022-10214-2, O2 series in Fig. 11), Zhang McGill
thesis 2024 Table 3.4 (compiled DED tensile table), and the JMRT 2024 laser
wire travel-speed paper (10.1016/j.jmrt.2024.11.120).

Conclusion unchanged: literature gives means across different machines, not
coupon-level scatter from one process, so it cannot stand in for a
qualification replay. It is good for showing the oxygen and strategy effects
above in the proposal's background section.
