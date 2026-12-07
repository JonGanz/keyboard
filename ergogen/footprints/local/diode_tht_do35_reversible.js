// Reversible through-hole diode for DO-35 (1N4148), 7.62 mm pitch, lying horizontally.
//
// Plated holes exist on both faces, so the diode can be soldered from either side and the board flips freely.
// Body outline and cathode band are silkscreened on F.SilkS and B.SilkS, so the polarity is visible on both
// faces. The band sits at the cathode (pad 1, west, -x in the footprint frame).
// ceoloide's diode_tht_sod123 was not used: its THT pattern is a fallback for a SOD-123 SMD pattern and its
// symbol is not a DO-35 outline.
//
// Nets (col2row): from = anode (pad 2, per-key net), to = cathode (pad 1, row net)
//
// Params:
//   pitch: default 7.62, hole spacing
//   pad_diameter: default 1.8, copper (1N4148 lead 0.5 mm; 0.9 drill leaves 0.45 mm annular ring)
//   drill: default 0.9
//   include_courtyards: default true, adds F/B.CrtYd outline around pads and body

module.exports = {
  params: {
    designator: 'D',
    pitch: 7.62,
    pad_diameter: 1.8,
    drill: 0.9,
    include_courtyards: true,
    from: undefined,
    to: undefined,
  },
  body: p => {
    const fmt = n => Number(n.toFixed(4))
    const half = p.pitch / 2
    const pad_size = p.pad_diameter
    const body_half_length = 2.25 // DO-35 glass body 3.9 mm max, plus margin
    const body_half_width = 1.05 // 1.7 mm max
    const band_x = -body_half_length + 0.9

    const silk = face => {
      const line = (x1, y1, x2, y2, w) =>
        `(fp_line (start ${fmt(x1)} ${fmt(y1)}) (end ${fmt(x2)} ${fmt(y2)}) (layer "${face}.SilkS") (stroke (width ${w}) (type solid)))`
      return [
        line(-body_half_length, -body_half_width, body_half_length, -body_half_width, 0.15),
        line(body_half_length, -body_half_width, body_half_length, body_half_width, 0.15),
        line(body_half_length, body_half_width, -body_half_length, body_half_width, 0.15),
        line(-body_half_length, body_half_width, -body_half_length, -body_half_width, 0.15),
        line(band_x, -body_half_width, band_x, body_half_width, 0.4), // cathode band
        line(-body_half_length, 0, -half + pad_size / 2 + 0.25, 0, 0.15), // lead stubs toward the pads
        line(body_half_length, 0, half - pad_size / 2 - 0.25, 0, 0.15),
      ].join('\n    ')
    }

    const courtyard = face => {
      const x = half + pad_size / 2 + 0.25
      const y = Math.max(pad_size / 2, body_half_width) + 0.25
      return `(fp_rect (start ${fmt(-x)} ${fmt(-y)}) (end ${fmt(x)} ${fmt(y)}) (layer "${face}.CrtYd") (stroke (width 0.05) (type solid)) (fill none))`
    }

    return `
  (footprint "local:diode_tht_do35_reversible"
    (layer "F.Cu")
    ${p.at}
    (property "Reference" "${p.ref}" (at 0 1.9 ${p.r}) (layer "F.SilkS") ${p.ref_hide} (effects (font (size 0.8 0.8) (thickness 0.12))))
    ${silk('F')}
    ${silk('B')}
    ${p.include_courtyards ? courtyard('F') + '\n    ' + courtyard('B') : ''}
    (pad "1" thru_hole rect (at ${-half} 0 ${p.r}) (size ${pad_size} ${pad_size}) (drill ${p.drill}) (layers "*.Cu" "*.Mask") ${p.to.str})
    (pad "2" thru_hole circle (at ${half} 0 ${p.r}) (size ${pad_size} ${pad_size}) (drill ${p.drill}) (layers "*.Cu" "*.Mask") ${p.from.str})
  )
  `
  },
}
