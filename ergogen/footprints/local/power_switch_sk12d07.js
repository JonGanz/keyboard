// SK12D07VG right-angle SPDT slide switch (power switch), through-hole, reversible.
//
// Geometry: Shou Han SK12D07VG3 datasheet (LCSC C431547) and the vendor drawing in
// docs/ref/sk12d07vg-drawing.png. See docs/decisions.md decision 19.
//
// Orientation (front view, KiCad coords, y down): pin row on the X axis, pins 1-2-3 west to east,
// lever pointing north (y < 0). Body 8.7 x 4.4 mm, front face (lever side) 2.2 mm north of the pin row.
// All holes lie on one line, so the footprint is mirror-symmetric: the switch can sit on either face.
//
// Switching: the slider joins the common pin (2) to the throw on the lever's side. Lever toward
// pin 1 = on. Pin 3 is left unconnected.
//
// Nets:
//   from: common pin 2 (e.g. battery +)
//   to: pin 1, the "on" throw (e.g. controller RAW / B+)
//
// Params:
//   pin_drill: default 0.9 (pins 0.5 x 0.3)
//   pin_pad: default 1.6
//   leg_slot: default [0.8, 1.6] (frame legs 1.2 x 0.4, forked), plated, no net
//   leg_pad: default [1.4, 2.2]
//   lever_length: default 4 (VG4). Drawn on Dwgs.User with its 2 mm travel
//   include_labels: default true, adds "ON" silkscreen next to pin 1 on both faces
//   include_courtyards: default true, body + lever travel on F.CrtYd and B.CrtYd

const PIN_X = [-2, 0, 2]
const LEG_X = 4.15
const BODY = [8.7, 4.4]
const BODY_FRONT_Y = -2.2
const LEVER_WIDTH = 2
const LEVER_TRAVEL = 2
const COURTYARD_MARGIN = 0.25
const SILK_PAD_GAP = 0.2

module.exports = {
  params: {
    designator: 'PWR',
    labels: [], // local addition: [[text, dx, dy, angle], ...] silkscreen labels, see body
    pin_drill: 0.9,
    pin_pad: 1.6,
    leg_slot: [0.8, 1.6],
    leg_pad: [1.4, 2.2],
    lever_length: 4,
    include_labels: true,
    include_courtyards: true,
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
    const [body_w, body_h] = BODY
    const [slot_w, slot_h] = p.leg_slot
    const [leg_pad_w, leg_pad_h] = p.leg_pad
    if (slot_w > leg_pad_w || slot_h > leg_pad_h) throw new Error('power_switch_sk12d07: leg_slot larger than leg_pad')
    if (p.pin_drill >= p.pin_pad) throw new Error('power_switch_sk12d07: pin_drill must be smaller than pin_pad')

    const pin = (num, x, net) =>
      `(pad "${num}" thru_hole circle (at ${fmt(x)} 0 ${p.r}) (size ${p.pin_pad} ${p.pin_pad}) (drill ${p.pin_drill}) (layers "*.Cu" "*.Mask")${net ? ' ' + net.str : ''})`

    const leg = x =>
      `(pad "" thru_hole oval (at ${fmt(x)} 0 ${p.r}) (size ${leg_pad_w} ${leg_pad_h}) (drill oval ${slot_w} ${slot_h}) (layers "*.Cu" "*.Mask"))`

    const line = ([x1, y1], [x2, y2], layer, width) =>
      `(fp_line (start ${fmt(x1)} ${fmt(y1)}) (end ${fmt(x2)} ${fmt(y2)}) (stroke (width ${width}) (type solid)) (layer "${layer}"))`

    const rect = ([x1, y1], [x2, y2], layer, width) =>
      `(fp_rect (start ${fmt(x1)} ${fmt(y1)}) (end ${fmt(x2)} ${fmt(y2)}) (stroke (width ${width}) (type solid)) (fill none) (layer "${layer}"))`

    const label = (text, [x, y], face) =>
      `(fp_text user "${text}" (at ${fmt(x)} ${fmt(y)} ${p.r}) (layer "${face}.SilkS") (effects (font (size 1 1) (thickness 0.15))${face === 'B' ? ' (justify mirror)' : ''}))`

    const pads = [
      pin('1', PIN_X[0], p.to),
      pin('2', PIN_X[1], p.from),
      pin('3', PIN_X[2], undefined),
      leg(-LEG_X),
      leg(LEG_X),
    ]

    // Body outline on both faces. The short sides stop clear of the leg pads.
    const hx = body_w / 2
    const hy = body_h / 2
    const side_end = leg_pad_h / 2 + SILK_PAD_GAP
    const silk = ['F', 'B'].flatMap(face => {
      const layer = `${face}.SilkS`
      return [
        line([-hx, -hy], [hx, -hy], layer, 0.15),
        line([-hx, hy], [hx, hy], layer, 0.15),
        ...[-hx, hx].flatMap(x => [
          line([x, -hy], [x, -side_end], layer, 0.15),
          line([x, side_end], [x, hy], layer, 0.15),
        ]),
      ]
    })

    const labels = !p.include_labels ? [] : ['F', 'B'].map(face => label('ON', [PIN_X[0], hy + 1], face))

    // Lever with its travel, in front of the body (usually past the board edge).
    const lever_half = (LEVER_WIDTH + LEVER_TRAVEL) / 2
    const lever_tip = BODY_FRONT_Y - p.lever_length
    const lever = [
      rect([-lever_half, lever_tip], [lever_half, BODY_FRONT_Y], 'Dwgs.User', 0.1),
      line([-lever_half + LEVER_WIDTH, lever_tip], [-lever_half + LEVER_WIDTH, BODY_FRONT_Y], 'Dwgs.User', 0.05),
    ]

    const m = COURTYARD_MARGIN
    const courtyard_pts = [
      [-hx - m, -hy - m], [-lever_half - m, -hy - m], [-lever_half - m, lever_tip - m],
      [lever_half + m, lever_tip - m], [lever_half + m, -hy - m], [hx + m, -hy - m],
      [hx + m, hy + m], [-hx - m, hy + m],
    ]
    const courtyard = face =>
      `(fp_poly (pts ${courtyard_pts.map(([x, y]) => `(xy ${fmt(x)} ${fmt(y)})`).join(' ')}) (stroke (width 0.05) (type solid)) (fill none) (layer "${face}.CrtYd"))`
    const courtyards = !p.include_courtyards ? [] : [courtyard('F'), courtyard('B')]

    return `
  (footprint "local:power_switch_sk12d07"
    (layer "F.Cu")
    ${p.at}
    (property "Reference" "${p.ref}" (at ${PIN_X[2]} ${fmt(hy + 1)} ${p.r}) (layer "F.SilkS") ${p.ref_hide} (effects (font (size 1 1) (thickness 0.15))))
    ${pads.join('\n    ')}
    ${silk.join('\n    ')}
    ${labels.join('\n    ')}
    ${silk_labels}
    ${lever.join('\n    ')}
    ${courtyards.join('\n    ')}
  )
  `
  },
}
