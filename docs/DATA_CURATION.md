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
