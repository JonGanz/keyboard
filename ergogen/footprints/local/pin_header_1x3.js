// Straight 1x3 pin header (2.54 mm) with plated holes, pins in a column along Y, pin 1 north (-y in the file).
//
// Reversible board: flipping the PCB mirrors X but keeps Y, so a column along Y keeps its north-to-south pin order on
// both halves and the nets never swap; the part is inserted from whichever face is the case-floor face. Silkscreen,
// pin labels and the courtyard exist on both faces (B texts mirrored so they read from the back).
//
// Nets: pin_1 .. pin_3 (north to south)
//
// Params:
//   courtyard_margin: default 0.25
//   drill: default 1.0
//   label: default '' ; text written along the column on both faces, east side (two lines: label, label2)
//   label2: default ''
//   pad_diameter: default 1.7
//   pin_labels: default '' ; comma-separated short texts west of the pins on both faces, e.g. '5V,DAT,GND'
//   pitch: default 2.54

module.exports = {
  params: {
    designator: 'J',
    pitch: 2.54,
    pad_diameter: 1.7,
    drill: 1.0,
    courtyard_margin: 0.25,
    pin_1: undefined,
    pin_2: undefined,
    pin_3: undefined,
    pin_labels: '',
    label: '',
    label2: '',
  },
  body: p => {
    const fmt = n => Number(n.toFixed(4))
    const pins = [p.pin_1, p.pin_2, p.pin_3]
    const pin_labels = p.pin_labels ? p.pin_labels.split(',') : []
    if (p.drill >= p.pad_diameter) throw new Error('pin_header_1x3: drill must be smaller than pad_diameter')
    const count = pins.length
    const y_at = i => (i - (count - 1) / 2) * p.pitch
    const half_w = 1.27
    const half_h = (count * p.pitch) / 2  // housing outline
    const pad_h = ((count - 1) * p.pitch) / 2 + p.pad_diameter / 2  // courtyard hugs the outer pads
    const margin = p.courtyard_margin
    const court_w = Math.max(half_w, p.pad_diameter / 2)

    const line = (face, x1, y1, x2, y2) =>
      `(fp_line (start ${fmt(x1)} ${fmt(y1)}) (end ${fmt(x2)} ${fmt(y2)}) (layer "${face}.SilkS") (stroke (width 0.12) (type solid)))`
    const text = (face, str, x, y, angle) =>
      `(fp_text user "${str}" (at ${fmt(x)} ${fmt(y)} ${angle}) (layer "${face}.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))${face === 'B' ? ' (justify mirror)' : ''}))`

    // Housing outline on both faces, with a gap round every pad.
    const outline = face => [
      line(face, -half_w, -half_h, half_w, -half_h),
      line(face, -half_w, half_h, half_w, half_h),
      line(face, -half_w, -half_h, -half_w, half_h),
      line(face, half_w, -half_h, half_w, half_h),
    ].join('\n    ')

    const labels = face => {
      // Column text reads bottom to top from the front; mirrored on the back it reads the same way seen from there.
      const rows = [p.label, p.label2].filter(s => s).map((s, i) => text(face, s, 2.15 + 1.0 * i, 0, 90))
      const texts = pin_labels.map((s, i) => text(face, s, -(half_w + 0.4 + (s.length * 0.8) / 2), y_at(i), 0))
      return [...rows, ...texts].join('\n    ')
    }

    const court = face =>
      `(fp_rect (start ${fmt(-court_w - margin)} ${fmt(-pad_h - margin)}) (end ${fmt(court_w + margin)} ${fmt(pad_h + margin)}) (layer "${face}.CrtYd") (stroke (width 0.05) (type solid)) (fill none))`

    const pads = pins
      .map((net, i) =>
        `(pad "${i + 1}" thru_hole ${i === 0 ? 'rect' : 'circle'} (at 0 ${fmt(y_at(i))} ${p.r}) (size ${p.pad_diameter} ${p.pad_diameter}) (drill ${p.drill}) (layers "*.Cu" "*.Mask") ${net.str})`)
      .join('\n    ')

    return `
  (footprint "local:pin_header_1x${count}"
    (layer "F.Cu")
    ${p.at}
    (property "Reference" "${p.ref}" (at 0 ${fmt(-half_h - margin - 0.8)} ${p.r}) (layer "F.SilkS") ${p.ref_hide} (effects (font (size 0.8 0.8) (thickness 0.12))))
    ${outline('F')}
    ${outline('B')}
    ${labels('F')}
    ${labels('B')}
    ${court('F')}
    ${court('B')}
    ${pads}
  )
  `
  },
}
