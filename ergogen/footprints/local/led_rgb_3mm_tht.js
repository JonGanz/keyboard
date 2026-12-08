// 3 mm RGB LED, 4 leads in a row, through-hole, for either face: pads on both faces, silkscreen on both faces.
//
// Lead order (standard 4-lead RGB LED, flat edge of the flange next to lead 1): R, common, G, B.
// Pad 2 (common) is square; fab layers name the leads. The footprint is NOT mirror-symmetric (R west, B east), so the flipped half
// needs the LED turned 180° (decision 15), which puts every lead in the pad of the same net on both halves:
//   left half:  insert from the front face, flat edge west (silkscreen "L" side, text readable from the front)
//   right half: insert from the back face, flat edge east as seen from the back, i.e. turned 180°
// F.SilkS and B.SilkS carry the same geometry, so each face shows the flat edge on the side where this
// face's user must put it (the back face is read mirrored).
//
// Nets: red, common, green, blue (pads 1-4)
//
// Params:
//   common_label: default 'K', letter on the fab layers for the common lead ('K' common cathode, 'A' anode)
//   drill: default 0.9
//   flange_diameter: default 3.4 (3 mm LED), body outline
//   flat_marker: default 'bar' (flat-edge bar across the pad row); 'stubs' = two short bars outside the pads, for
//     narrow pad gaps
//   include_courtyards: default true
//   pad_diameter: default 1.4
//   pitch: default 1.7 (lead pitch; leads are bent to fit, check the ordered part)

module.exports = {
  params: {
    designator: 'LED',
    labels: [], // local addition: [[text, dx, dy, angle], ...] silkscreen labels, see body
    pitch: 1.7,
    flat_marker: 'bar',
    pad_diameter: 1.4,
    drill: 0.9,
    flange_diameter: 3.4,
    common_label: 'K',
    include_courtyards: true,
    red: undefined,
    common: undefined,
    green: undefined,
    blue: undefined,
  },
  body: p => {
    const fmt = n => Number(n.toFixed(4))

    // Silkscreen labels on both faces, upright in board orientation (local addition, labels: [] = none).
    // Each entry: [text, dx, dy, angle]; (dx, dy) = offset from the footprint origin as seen on the board, angle 0 or 90
    // (absolute), "{ref}" = reference designator. The B copy is mirrored, so it reads correctly from the back.
    const silk_labels = p.labels.map(([text, bx, by, angle = 0]) => {
      const a = (p.r * Math.PI) / 180
      const x = Number((bx * Math.cos(a) - by * Math.sin(a)).toFixed(4))
      const y = Number((bx * Math.sin(a) + by * Math.cos(a)).toFixed(4))
      return ['F', 'B']
        .map(face => `(fp_text user "${text.replace('{ref}', p.ref)}" (at ${x} ${y} ${angle}) (layer "${face}.SilkS") (effects (font (size 1 1) (thickness 0.15))${face === 'B' ? ' (justify mirror)' : ''}))`)
        .join('\n    ')
    }).join('\n    ')
    if (p.drill >= p.pad_diameter) throw new Error('led_rgb_3mm_tht: drill must be smaller than pad_diameter')
    const radius = p.flange_diameter / 2
    const pad_x = [-1.5, -0.5, 0.5, 1.5].map(k => k * p.pitch)

    const courtyard = face => {
      const x = Math.max(pad_x[3] + p.pad_diameter / 2, radius) + 0.25
      const y = Math.max(p.pad_diameter / 2, radius) + 0.25
      return `(fp_rect (start ${fmt(-x)} ${fmt(-y)}) (end ${fmt(x)} ${fmt(y)}) (layer "${face}.CrtYd") (stroke (width 0.05) (type solid)) (fill none))`
    }

    // Flange circle drawn only above and below the pad row (no silkscreen over copper), plus the flat edge as a
    // vertical bar on the west side, in the gap between the pads of lead 1 and lead 2.
    const silk = face => {
      const line = (x1, y1, x2, y2) =>
        `(fp_line (start ${fmt(x1)} ${fmt(y1)}) (end ${fmt(x2)} ${fmt(y2)}) (layer "${face}.SilkS") (stroke (width 0.15) (type solid)))`
      const clear_y = p.pad_diameter / 2 + 0.2
      const steps = 36
      const points = Array.from({ length: steps + 1 }, (_, i) => {
        const angle = (2 * Math.PI * i) / steps
        return [radius * Math.cos(angle), radius * Math.sin(angle)]
      })
      const arcs = points.slice(1).map((end, i) => [points[i], end])
        .filter(([a, b]) => Math.abs(a[1]) > clear_y && Math.abs(b[1]) > clear_y)
        .map(([a, b]) => line(a[0], a[1], b[0], b[1]))
      const flat_x = (pad_x[0] + pad_x[1]) / 2
      // 'bar' crosses the pad row; 'stubs' keeps the silkscreen out of the (narrow) gap between lead 1 and 2
      const marker = p.flat_marker === 'stubs'
        ? [line(flat_x, -clear_y - 0.5, flat_x, -clear_y), line(flat_x, clear_y, flat_x, clear_y + 0.5)]
        : [line(flat_x, -clear_y, flat_x, clear_y)]
      return [...arcs, ...marker].join('\n    ')
    }

    const fab = face => ['R', p.common_label, 'G', 'B'].map((letter, i) =>
      `(fp_text user "${letter}" (at ${fmt(pad_x[i])} 0 ${p.r}) (layer "${face}.Fab") (effects (font (size 1 1) (thickness 0.15))${face === 'B' ? ' (justify mirror)' : ''}))`
    ).join('\n    ')

    const pad = (num, x, shape, net) =>
      `(pad "${num}" thru_hole ${shape} (at ${fmt(x)} 0 ${p.r}) (size ${p.pad_diameter} ${p.pad_diameter}) (drill ${p.drill}) (layers "*.Cu" "*.Mask") ${net.str})`

    return `
  (footprint "local:led_rgb_3mm_tht"
    (layer "F.Cu")
    ${p.at}
    (property "Reference" "${p.ref}" (at 0 ${fmt(-radius - 0.9)} ${p.r}) (layer "F.SilkS") ${p.ref_hide} (effects (font (size 1 1) (thickness 0.15))))
    ${silk('F')}
    ${silk('B')}
    ${silk_labels}
    ${fab('F')}
    ${fab('B')}
    ${p.include_courtyards ? courtyard('F') + '\n    ' + courtyard('B') : ''}
    ${pad(1, pad_x[0], 'circle', p.red)}
    ${pad(2, pad_x[1], 'rect', p.common)}
    ${pad(3, pad_x[2], 'circle', p.green)}
    ${pad(4, pad_x[3], 'circle', p.blue)}
  )
  `
  },
}
