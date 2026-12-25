# 画面记忆 scene spec (v1)

One YAML file per picture: `specs/roots/<rootId>.yaml` or `specs/words/<wordId>.yaml`.
Everything is drawn by code (`ink.py` engine + `prims.py` primitives); no AI images.

```yaml
id: tract                 # root id / word id in rootmind-content.json (checked by --check)
kind: root                # root | word
meaning: 拉；拖            # roots: must equal content meaning (checked)
gloss: draw, pull         # optional, for authors
chain: 朝一个方向看 → 只看到一面 → 方面   # words: required one-line text chain shown under the picture
root: spect               # words: the root the picture leans on (informational)
idea: 一个人后仰用绳子拖箱子   # one sentence: what the picture must say
seed: 123                 # optional; default = hash(id) → deterministic wobble
items:                    # drawn in order (later items on top)
  - {type: ground, y: 470, x: [40, 560], shadows: [[150, 50]]}
  - {type: person, name: p, hip: [150, 350], lean: -30, face: right, mood: strain,
     hands: {l: [215, 300], r: [232, 306]}, feet: {l: [112, 466], r: [196, 466]}, scarf: red}
  - {type: rope, pts: ["@p.hand_l+[-6,-2]", "@p.hand_r", [380, 342]]}
```

Canvas: 600×600 units, y down, angles in degrees (0 = right, 90 = down). Keep the
subject inside ~40..560 so nothing is clipped. Colours: `ink` (30,46,82), `red`
(vermilion 232,90,60), `gold` (214,170,70), `paper`. No text in pictures.

**Anchors.** A `person` with `name: p` publishes `@p.hand_l`, `@p.hand_r`, `@p.foot_l`,
`@p.foot_r`, `@p.head`, `@p.neck`, `@p.shoulder`, `@p.hip`; any later value may be
`"@p.hand_r"` or `"@p.hand_r+[dx,dy]"`. This is what makes ropes, balls and held
objects meet the hands exactly.

## Primitives

| type | key params |
|---|---|
| `person` | hip, lean, curve, face (right/left/front/back), look, scale, hands{l,r}, feet{l,r} (IK targets), bend{l_arm,r_arm,l_leg,r_leg} ±1, mood (calm/strain/happy/think), scarf (colour), head_wash, name |
| `eye` | at, size, look [dx,dy], ang, iris, lashes |
| `hand` | at (palm centre), scale, ang (0 = fingers up), flip, spread, curl 0..1, sleeve, sleeve_col |
| `profile_head` | at, scale, flip — open mouth, eye, ear, hair |
| `mouth` | at, size — front view, talking |
| `sound` | at, ang, span, n, r0, step — sound / speech arcs |
| `bubble` | at, rx, ry, kind speech/thought, tail, fill, dots[] |
| `sight` / `cone` | from, to, spread, opacity, edges, rays[] — gaze cone |
| `arrow` | pts, w, col, head — line arrow |
| `bold_arrow` | pts, width, head, col — ribbon arrow (U-turns, big moves) |
| `dashes` | pts, dash, gap, w, col, head — dashed trajectory (+ optional arrowhead) |
| `motion` | at, ang, n, len, gap — speed lines |
| `effort` | at, r, angles[], len — strain / emphasis ticks |
| `line` / `wash` | pts — free ink stroke / free watercolour fill |
| `ground` | y, x[a,b], shadows[[x, halfwidth]] |
| `ball` | at, r, col |
| `stone` | at, r — heavy irregular rock |
| `box` | at (front top-left), size, depth, dang, faces{front,top,side}, opacity{}, hatch[], tape |
| `blocks` | at (bottom-left), size, cells[[col,row]], cols[] — stacked bricks |
| `cart` | at, size, col — crate on wheels |
| `rope` | pts, thick, col — twisted rope |
| `paper_plane` | at, scale, ang, col |
| `scale` | at (pivot), arm, tilt, height, drop, pan, left/right: nested item with `off` |
| `door` | at, size, open 0..1, col |
| `house` | at (bottom centre), scale |
| `book` | at, scale, ang |
| `water` | y, x[a,b], rows, gap |
| `path` | near [xl, xr, y], far [x, y] — road receding |
| `star` / `heart` | at, r, col |

Adding a primitive: write `@prim("name") def fn(cv, it)` in `prims.py` using
`cv.stroke(pts, w=…)`, `cv.wash(pts, col=…)`, `cv.dashes(…)`, `dot(cv, c, r)`.

## Commands

```
python3 tools/pictures/render.py --check                         # validate ids/meanings/primitives
python3 tools/pictures/render.py --out build/pictures --grid g.jpg roots/spect.yaml …
python3 tools/pictures/mock_card.py pic.png mock.png              # card-back mock
```

Needs Python 3 + numpy, Pillow (webp), PyYAML, cairocffi (system libcairo).
Output: 600×600 PNG + WebP (quality stepped down until ≤ 25 KB; samples are 9–17 KB).
