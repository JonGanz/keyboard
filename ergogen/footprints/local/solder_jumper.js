// Two-pad solder jumper (open by default), copper and mask openings on both faces.
//
// Bridge the pads with a blob of solder on either face. Not polarized, so the board flips freely.
//
// Nets: from = pad 1 (west), to = pad 2 (east)
//
// Params:
//   gap: default 0.3, copper gap between the pads
//   label: default '', silkscreen text under the pads on both faces
//   pad_size: default [1.0, 1.6], width x height of each pad

module.exports = {
  params: {
    designator: 'JP',
    labels: [], // local addition: [[text, dx, dy, angle], ...] silkscreen labels, see body
    gap: 0.3,
    pad_size: [1.0, 1.6],
    label: '',
    from: undefined,
    to: undefined,
  },
  body: p => {
    const [pad_w, pad_h] = p.pad_size
    const pad_x = (p.gap + pad_w) / 2
    const half_width = p.gap / 2 + pad_w

    const courtyard = face =>
      `(fp_rect (start ${fmt(-half_width - 0.25)} ${fmt(-pad_h / 2 - 0.25)}) (end ${fmt(half_width + 0.25)} ${fmt(pad_h / 2 + 0.25)}) (layer "${face}.CrtYd") (stroke (width 0.05) (type solid)) (fill none))`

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

    const label = face => !p.label ? '' :
      `(fp_text user "${p.label}" (at 0 ${fmt(-pad_h / 2 - 0.9)} ${p.r}) (layer "${face}.SilkS") (effects (font (size 1 1) (thickness 0.15))${face === 'B' ? ' (justify mirror)' : ''}))`

    const smd = (num, x, face, net) =>
      `(pad "${num}" smd rect (at ${fmt(x)} 0 ${p.r}) (size ${pad_w} ${pad_h}) (layers "${face}.Cu" "${face}.Mask") ${net.str})`

    return `
  (footprint "local:solder_jumper"
    (layer "F.Cu")
    ${p.at}
    (property "Reference" "${p.ref}" (at 0 ${fmt(pad_h / 2 + 0.9)} ${p.r}) (layer "F.SilkS") ${p.ref_hide} (effects (font (size 1 1) (thickness 0.15))))
    ${label('F')}
    ${label('B')}
    ${silk_labels}
    ${courtyard('F')}
    ${courtyard('B')}
    ${smd(1, -pad_x, 'F', p.from)}
    ${smd(1, -pad_x, 'B', p.from)}
    ${smd(2, pad_x, 'F', p.to)}
    ${smd(2, pad_x, 'B', p.to)}
  )
  `
  },
}
