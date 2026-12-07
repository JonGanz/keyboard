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
// Choc v2: optional (choc_v2_support). Its corner post collides with the MX pads at the default
// rotation; see docs/decisions.md for which rotations allow it.
//
// Nets:
//   from, to: the two switch contacts (e.g. column net and diode anode net)
//
// Params:
//   choc_rotation: default 180. Choc rotation vs MX, clockwise on screen, in 90° steps
//   choc_v2_support: default false. Widens the centre hole to 5.0 for the v2 centre post
//   choc_v2_post_holes: default true. With choc_v2_support, adds the v2 corner post holes. At the
//     default rotation they hit the MX pads, so set false and clip the corner post off v2 switches
//   center_hole_diameter: default 4.1 (MX centre post 4.0; Choc v1 centre post fits)
//   post_hole_diameter: default 1.9 (MX pegs at ±5.08; Choc v1 posts at ±5.5 merge into one slot at 0°/180°)
//   include_labels: default true, adds "MX" / "CHOC" silkscreen next to the sockets on both faces
//   include_keycap: default false, adds 18x18 keycap outline on Dwgs.User

const MX_HOLES = [[-3.81, -2.54], [2.54, -5.08]]
const MX_PAD_FROM = [-7.085, -2.54]
const MX_PAD_TO = [5.842, -5.08]
const MX_PAD_SIZE = [2.55, 2.5]
const MX_CHAMFER_RATIO = 0.2
const MX_POST_X = 5.08

// Choc in ceoloide's orientation (pins north), switch on the front, socket on the back.
const CHOC_PIN_CENTER = [0, -5.95]
const CHOC_PIN_SIDE = [5, -3.75]
const CHOC_PAD_FROM = [-3.275, -5.95]
const CHOC_PAD_TO = [8.275, -3.75]
const CHOC_PAD_SIZE = 2.6
const CHOC_CHAMFER_RATIO = 0.455
const CHOC_V1_POST_X = 5.5
const CHOC_V2_POST = [-5, 5.15]
const CHOC_V2_POST_DIAMETER = 1.6
const CHOC_V2_CENTER_DIAMETER = 5.0

module.exports = {
  params: {
    designator: 'S',
    choc_rotation: 180,
    choc_v2_support: false,
    choc_v2_post_holes: true,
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
    const angle = ((p.choc_rotation % 360) + 360) % 360
    if (angle % 90 !== 0) throw new Error('switch_mx_choc_reversible: choc_rotation must be a multiple of 90')
    const rad = angle * Math.PI / 180
    const rot = ([x, y]) => [x * Math.cos(rad) - y * Math.sin(rad), x * Math.sin(rad) + y * Math.cos(rad)]
    const corner_toward = ([px, py], [hx, hy]) => `${hy < py ? 'top' : 'bottom'}_${hx < px ? 'left' : 'right'}`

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

    // Choc geometry after rotation; "back" serves a switch on the front, "front" is its mirror.
    const choc_center_pin = rot(CHOC_PIN_CENTER)
    const choc_side_back = rot(CHOC_PIN_SIDE)
    const choc_side_front = mirror(choc_side_back)
    const choc_from_back = rot(CHOC_PAD_FROM)
    const choc_from_front = mirror(choc_from_back)
    const choc_to_back = rot(CHOC_PAD_TO)
    const choc_square = [CHOC_PAD_SIZE, CHOC_PAD_SIZE]

    const center_diameter = p.choc_v2_support
      ? Math.max(p.center_hole_diameter, CHOC_V2_CENTER_DIAMETER)
      : p.center_hole_diameter

    const posts = []
    if (angle % 180 === 0) {
      // Choc v1 posts stay on the X axis and merge with the MX pegs into one slot per side.
      const slot_center = (MX_POST_X + CHOC_V1_POST_X) / 2
      const slot_length = CHOC_V1_POST_X - MX_POST_X + p.post_hole_diameter
      posts.push(npth_slot(slot_center, slot_length, p.post_hole_diameter))
      posts.push(npth_slot(-slot_center, slot_length, p.post_hole_diameter))
    } else {
      posts.push(npth_circle([MX_POST_X, 0], p.post_hole_diameter))
      posts.push(npth_circle([-MX_POST_X, 0], p.post_hole_diameter))
      posts.push(npth_circle(rot([CHOC_V1_POST_X, 0]), p.post_hole_diameter))
      posts.push(npth_circle(rot([-CHOC_V1_POST_X, 0]), p.post_hole_diameter))
    }
    if (p.choc_v2_support && p.choc_v2_post_holes) {
      const v2_post = rot(CHOC_V2_POST)
      posts.push(npth_circle(v2_post, CHOC_V2_POST_DIAMETER))
      posts.push(npth_circle(mirror(v2_post), CHOC_V2_POST_DIAMETER))
    }

    const choc_pin_holes = Math.abs(choc_center_pin[0]) < 1e-9
      ? [choc_center_pin] // on the mirror axis, shared by both faces
      : [choc_center_pin, mirror(choc_center_pin)]

    const holes = [
      npth_circle([0, 0], center_diameter),
      ...posts,
      ...MX_HOLES.map(h => npth_circle(h, 3)),
      ...MX_HOLES.map(h => npth_circle(mirror(h), 3)),
      ...choc_pin_holes.map(h => npth_circle(h, 3)),
      npth_circle(choc_side_back, 3),
      npth_circle(choc_side_front, 3),
    ]

    // Back face sockets serve switches mounted on the front, and vice versa.
    const pads = [
      smd_rect('1', MX_PAD_FROM, MX_PAD_SIZE, 'B', p.from),
      smd_chamfered('2', MX_PAD_TO, MX_PAD_SIZE, MX_CHAMFER_RATIO, 'B', 'bottom_left', p.to),
      smd_rect('1', mirror(MX_PAD_FROM), MX_PAD_SIZE, 'F', p.from),
      smd_chamfered('2', mirror(MX_PAD_TO), MX_PAD_SIZE, MX_CHAMFER_RATIO, 'F', 'bottom_right', p.to),
      smd_chamfered('1', choc_from_back, choc_square, CHOC_CHAMFER_RATIO, 'B',
        corner_toward(choc_from_back, choc_side_front), p.from),
      smd_rect('2', choc_to_back, choc_square, 'B', p.to),
      smd_chamfered('1', choc_from_front, choc_square, CHOC_CHAMFER_RATIO, 'F',
        corner_toward(choc_from_front, choc_side_back), p.from),
      smd_rect('2', mirror(choc_to_back), choc_square, 'F', p.to),
    ]

    const labels = !p.include_labels ? [] : ['F', 'B'].flatMap(face => [
      label('MX', [0, -7.9], face),
      label('CHOC', rot([0, -8.6]), face),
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
