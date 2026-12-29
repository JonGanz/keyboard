# Print settings (Snapmaker U1, Orca Slicer)

Starting point, 2026-12-29. Not yet printed; edit the tables as we tweak and log what changed and what happened.
Assumed: 0.4 mm nozzle, 0.2 mm layers, PETG or ASA. Option names may differ slightly between Orca versions.

## Cover (prints bottom down, supports needed)

Supports under the controller roof, partition walls, the six tabs and the skin underside, all reachable from the bed.

| Setting (Support tab) | Value | Why / what to tweak |
|---|---|---|
| Enable support | on | |
| Type / style | normal(auto) + Default, or tree(auto) + Tree Hybrid | try Hybrid first |
| On build plate only | on | nothing rests on the model |
| Threshold angle | 50 | skin and slope are shallow |
| Top Z distance | 0.30 (PLA: 0.25) | biggest lever on ease of removal: raise if fused, lower if the roof sags |
| Bottom Z distance | 0.2 | only matters off-bed |
| Support/object XY distance | 0.8 | |
| Base pattern / spacing | Rectilinear, about 2.5 mm (about 15 %) | |
| Top interface layers | 1 | |
| Interface pattern | Rectilinear Interleaved | |
| Top interface spacing | 0.5-1.0 mm | loose: the finish is hidden |
| Bottom interface layers | 0 | |
| Raft layers | 0 | |
| Tree wall loops (tree only) | 2 | keeps trees in one piece |

Optional (U1): a PLA slot as the support interface filament, PETG for body and base. PLA does not bond to PETG, so the interface pops off. Costs a prime tower and some purge.

Pilot bores: six tab holes, 1.5 mm, 2.1 mm deep, open at the bottom. Add a negative-part cylinder (1.5 mm dia, 2.5 mm tall) in each, or paint a support blocker, so the slicer leaves them empty. The USB and power notches are open at the bottom too: check no support is left in them.

## Tray and plate

No supports needed (tray floor down, plate top face down). Walls 4, infill 20 %, 0.2 mm layers as a start.

## Print log

| Date | Piece | Change | Result |
|---|---|---|---|
