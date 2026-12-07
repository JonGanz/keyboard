// Universal reversible hotswap footprint: MX (upright) + Kailh Choc v1 (turned 180°).
//
// Geometry derived from ceoloide/ergogen-footprints switch_mx.js and switch_choc_v1_v2.js
// (MIT, Marco Massarelli). See docs/decisions.md "Reversible analysis".
//
// Orientation (front view, KiCad coords, y down):
//   - MX switch pins north (y < 0), LED window south. Standard MX orientation.
//   - Choc v1 switch turned 180°: pins south (y > 0). Choc v1 stem is symmetric, so keycaps are unaffected.
//   - Every socket exists on both faces (mirrored in X), so one PCB works as left or right half.
//   - Each MX pin hole overlaps its mirrored twin by 0.16 mm (figure-8 cut), as in ceoloide's reversible MX.
//   - The switch goes on the face opposite its socket. Populate one socket type, on the bottom face only.
//
// Not supported: Choc v2. Its corner post (±5, -5.15 after turning) lands inside the MX socket pads.
//
// Nets:
//   from, to: the two switch contacts (e.g. column net and diode anode net)
//
// Params:
//   center_hole_diameter: default 4.1 (MX centre post 4.0; Choc v1 centre post fits)
//   post_hole_diameter: default 1.9 (MX pegs at ±5.08 and Choc v1 posts at ±5.5 share one slot)
//   include_labels: default true, adds "MX" / "CHOC" silkscreen next to the sockets on both faces
//   include_keycap: default false, adds 18x18 keycap outline on Dwgs.User

const MX_HOLES = [[-3.81, -2.54], [2.54, -5.08]]
const MX_PAD_FROM = [-7.085, -2.54]
const MX_PAD_TO = [5.842, -5.08]
const MX_PAD_SIZE = [2.55, 2.5]

// Choc v1 after turning 180°: pins at (0, 5.95) and (-5, 3.75)
const CHOC_HOLES = [[0, 5.95], [-5, 3.75]]
const CHOC_PAD_FROM = [3.275, 5.95]
const CHOC_PAD_TO = [-8.275, 3.75]
const CHOC_PAD_SIZE = 2.6
const CHOC_CHAMFER_RATIO = 0.455
const MX_CHAMFER_RATIO = 0.2

const MX_POST_X = 5.08
const CHOC_POST_X = 5.5

module.exports = {
  params: {
    designator: 'S',
    center_hole_diameter: 4.1,
    post_hole_diameter: 1.9,
    include_labels: true,
    include_keycap: false,
    from: undefined,
    to: undefined,
  },
  body: p => {
    const fmt = n => Number(n.toFixed(4))
    const mirror = ([x, y]) => [-x, y]

    const npth_circle = ([x, y], d) =>
      `(pad "" np_thru_hole circle (at ${fmt(x)} ${fmt(y)} ${p.r}) (size ${d} ${d}) (drill ${d}) (layers "*.Cu" "*.Mask"))`

    const npth_slot = (x, length, width) =>
      `(pad "" np_thru_hole oval (at ${fmt(x)} 0 ${p.r}) (size ${fmt(length)} ${width}) (drill oval ${fmt(length)} ${width}) (layers "*.Cu" "*.Mask"))`

    const smd_rect = (num, [x, y], [w, h], face, net) =>
      `(pad "${num}" smd rect (at ${fmt(x)} ${fmt(y)} ${p.r}) (size ${w} ${h}) (layers "${face}.Cu" "${face}.Paste" "${face}.Mask") ${net.str})`

    // Pads next to a mirrored hole get one corner chamfered, as in ceoloide's reversible MX and Choc.
    const smd_chamfered = (num, [x, y], [w, h], ratio, face, corner, net) =>
      `(pad "${num}" smd roundrect (at ${fmt(x)} ${fmt(y)} ${p.r}) (size ${w} ${h}) (layers "${face}.Cu" "${face}.Paste" "${face}.Mask") (roundrect_rratio 0) (chamfer_ratio ${ratio}) (chamfer ${corner}) ${net.str})`

    const label = (text, [x, y], face) =>
      `(fp_text user "${text}" (at ${fmt(x)} ${fmt(y)} ${p.r}) (layer "${face}.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))${face === 'B' ? ' (justify mirror)' : ''}))`

    const slot_center = (MX_POST_X + CHOC_POST_X) / 2
    const slot_length = CHOC_POST_X - MX_POST_X + p.post_hole_diameter

    const holes = [
      npth_circle([0, 0], p.center_hole_diameter),
      npth_slot(slot_center, slot_length, p.post_hole_diameter),
      npth_slot(-slot_center, slot_length, p.post_hole_diameter),
      ...MX_HOLES.map(h => npth_circle(h, 3)),
      ...MX_HOLES.map(h => npth_circle(mirror(h), 3)),
      npth_circle(CHOC_HOLES[0], 3), // on the axis, shared by both faces
      npth_circle(CHOC_HOLES[1], 3),
      npth_circle(mirror(CHOC_HOLES[1]), 3),
    ]

    // Back face sockets serve switches mounted on the front, and vice versa.
    const pads = [
      smd_rect('1', MX_PAD_FROM, MX_PAD_SIZE, 'B', p.from),
      smd_chamfered('2', MX_PAD_TO, MX_PAD_SIZE, MX_CHAMFER_RATIO, 'B', 'bottom_left', p.to),
      smd_rect('1', mirror(MX_PAD_FROM), MX_PAD_SIZE, 'F', p.from),
      smd_chamfered('2', mirror(MX_PAD_TO), MX_PAD_SIZE, MX_CHAMFER_RATIO, 'F', 'bottom_right', p.to),
      smd_chamfered('1', CHOC_PAD_FROM, [CHOC_PAD_SIZE, CHOC_PAD_SIZE], CHOC_CHAMFER_RATIO, 'B', 'top_right', p.from),
      smd_rect('2', CHOC_PAD_TO, [CHOC_PAD_SIZE, CHOC_PAD_SIZE], 'B', p.to),
      smd_chamfered('1', mirror(CHOC_PAD_FROM), [CHOC_PAD_SIZE, CHOC_PAD_SIZE], CHOC_CHAMFER_RATIO, 'F', 'top_left', p.from),
      smd_rect('2', mirror(CHOC_PAD_TO), [CHOC_PAD_SIZE, CHOC_PAD_SIZE], 'F', p.to),
    ]

    const labels = !p.include_labels ? [] : ['F', 'B'].flatMap(face => [
      label('MX', [0, -7.9], face),
      label('CHOC', [0, 8.6], face),
    ])

    const keycap = !p.include_keycap ? '' :
      `(fp_rect (start -9 -9) (end 9 9) (layer "Dwgs.User") (stroke (width 0.15) (type solid)) (fill none))`

    return `
  (footprint "local:switch_mx_choc_reversible"
    (layer "F.Cu")
    ${p.at}
    (property "Reference" "${p.ref}" (at -6.5 8.6 ${p.r}) (layer "F.SilkS") ${p.ref_hide} (effects (font (size 0.8 0.8) (thickness 0.12))))
    (attr exclude_from_pos_files exclude_from_bom)
    ${holes.join('\n    ')}
    ${pads.join('\n    ')}
    ${labels.join('\n    ')}
    ${keycap}
  )
  `
  },
}
