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

    const label = face => !p.label ? '' :
      `(fp_text user "${p.label}" (at 0 ${fmt(-pad_h / 2 - 0.9)} ${p.r}) (layer "${face}.SilkS") (effects (font (size 0.8 0.8) (thickness 0.1))${face === 'B' ? ' (justify mirror)' : ''}))`

    const smd = (num, x, face, net) =>
      `(pad "${num}" smd rect (at ${fmt(x)} 0 ${p.r}) (size ${pad_w} ${pad_h}) (layers "${face}.Cu" "${face}.Mask") ${net.str})`

    return `
  (footprint "local:solder_jumper"
    (layer "F.Cu")
    ${p.at}
    (property "Reference" "${p.ref}" (at 0 ${fmt(pad_h / 2 + 0.9)} ${p.r}) (layer "F.SilkS") ${p.ref_hide} (effects (font (size 0.8 0.8) (thickness 0.1))))
    ${label('F')}
    ${label('B')}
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
