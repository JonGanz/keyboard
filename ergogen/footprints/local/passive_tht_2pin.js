// Two-pin through-hole part with plated holes on both faces: standing axial resistor, radial PTC fuse.
//
// The part is not polarized, so the board flips freely; body outline is silkscreened on F.SilkS and B.SilkS and
// the courtyard on both faces. Pads sit at +-pitch/2 on the X axis, pad 1 west (-x), pad 2 east.
//
// Nets: from = pad 1, to = pad 2
//
// Params:
//   body: default 'circle'. 'circle' = round body (standing axial resistor) drawn around one pad, as the resistor
//     stands on that lead; 'rect' = block body (radial PTC) centred between the pads
//   body_pad: default 1, pad (1 or 2) the circle body is drawn around
//   body_size: default [2.5, 2.5]; circle diameter is body_size[0], rect is width x height
//   courtyard_margin: default 0.25
//   drill: default 0.9
//   include_courtyards: default true
//   pad_diameter: default 1.6
//   pitch: default 2.54

module.exports = {
  params: {
    designator: 'R',
    labels: [], // local addition: [[text, dx, dy, angle], ...] silkscreen labels, see body
    pitch: 2.54,
    pad_diameter: 1.6,
    drill: 0.9,
    body: 'circle',
    body_pad: 1,
    body_size: [2.5, 2.5],
    include_courtyards: true,
    courtyard_margin: 0.25,
    from: undefined,
    to: undefined,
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
    const half = p.pitch / 2
    const [body_w, body_h] = p.body_size
    if (!['circle', 'rect'].includes(p.body)) throw new Error('passive_tht_2pin: body must be circle or rect')
    if (![1, 2].includes(p.body_pad)) throw new Error('passive_tht_2pin: body_pad must be 1 or 2')
    const circle_x = p.body_pad === 1 ? -half : half
    if (p.drill >= p.pad_diameter) throw new Error('passive_tht_2pin: drill must be smaller than pad_diameter')

    // Courtyard: box around pads and body.
    const box = (() => {
      const pad_x = half + p.pad_diameter / 2
      const [body_x1, body_x2] = p.body === 'circle' ? [circle_x - body_w / 2, circle_x + body_w / 2] : [-body_w / 2, body_w / 2]
      const body_y = body_h / 2
      const margin = p.courtyard_margin
      return {
        x1: Math.min(-pad_x, body_x1) - margin,
        x2: Math.max(pad_x, body_x2) + margin,
        y: Math.max(p.pad_diameter / 2, body_y) + margin,
      }
    })()

    const courtyard = face =>
      `(fp_rect (start ${fmt(box.x1)} ${fmt(-box.y)}) (end ${fmt(box.x2)} ${fmt(box.y)}) (layer "${face}.CrtYd") (stroke (width 0.05) (type solid)) (fill none))`

    // Circle around the pad that carries the body; rectangle drawn only where it does not cross the pad copper.
    const silk = face => {
      const line = (x1, y1, x2, y2) =>
        `(fp_line (start ${fmt(x1)} ${fmt(y1)}) (end ${fmt(x2)} ${fmt(y2)}) (layer "${face}.SilkS") (stroke (width 0.15) (type solid)))`
      if (p.body === 'circle') {
        return `(fp_circle (center ${fmt(circle_x)} 0) (end ${fmt(circle_x + body_w / 2)} 0) (layer "${face}.SilkS") (stroke (width 0.15) (type solid)) (fill none))`
      }
      const x = body_w / 2
      const y = body_h / 2
      const pad_y = p.pad_diameter / 2 + 0.2
      return [
        line(-x, -y, x, -y),
        line(-x, y, x, y),
        ...[-x, x].flatMap(side => (y > pad_y ? [line(side, -y, side, -pad_y), line(side, pad_y, side, y)] : [])),
      ].join('\n    ')
    }

    return `
  (footprint "local:passive_tht_2pin"
    (layer "F.Cu")
    ${p.at}
    (property "Reference" "${p.ref}" (at 0 ${fmt(box.y + 0.8)} ${p.r}) (layer "F.SilkS") ${p.ref_hide} (effects (font (size 1 1) (thickness 0.15))))
    ${silk('F')}
    ${silk('B')}
    ${silk_labels}
    ${p.include_courtyards ? courtyard('F') + '\n    ' + courtyard('B') : ''}
    (pad "1" thru_hole rect (at ${fmt(-half)} 0 ${p.r}) (size ${p.pad_diameter} ${p.pad_diameter}) (drill ${p.drill}) (layers "*.Cu" "*.Mask") ${p.from.str})
    (pad "2" thru_hole circle (at ${fmt(half)} 0 ${p.r}) (size ${p.pad_diameter} ${p.pad_diameter}) (drill ${p.drill}) (layers "*.Cu" "*.Mask") ${p.to.str})
  )
  `
  },
}
