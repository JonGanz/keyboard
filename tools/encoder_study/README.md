# Encoder at T5: offset study (2026-12-07)

Evidence for decision 18: stock EC11 next to T5's universal switch footprint, no bent legs.
Builds on `tools/render_placement.py` (keep-outs, parts, holes); `ctrl_encoder` is removed from the parts so the study can place it.

```sh
npx ergogen ergogen -o build/main -d --clean
cd tools/encoder_study
../../.venv/bin/python search.py                          # grid search, writes results.json
../../.venv/bin/python candidates.py 120,7.75,4.5 210,13,2.25   # A (chosen), B
../../.venv/bin/python render.py ...                      # docs/img/encoder-t5-offset.svg; see its usage line
```

Offsets are in T5's frame (east +x, north +y); `rot` is the EC11 footprint rotation.
Result A: shaft (125.29, −13.20) board frame; min margin over limits 0.17 mm (hole/copper, limit 0.2);
needs T5 diode at key-local (−2.0, +8.75). Diodes modelled as solid 10 × 2.4 mm boxes (conservative).
