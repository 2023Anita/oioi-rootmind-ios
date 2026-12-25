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
(vermilion 232,90,60), `gold` (214,170,70), `paper`, plus two muted accents used
sparingly: `sage` (118,150,104, plants) and `sky` (112,150,192, water/air). No text,
letters, digits or religious symbols in pictures.

**Duplicate root ids.** `pot` appears twice in rootmind-content.json (能够 / 罐). Such a
spec sets `file:` (pot-power / pot-drink) and `sense:` (0 / 1 = order of appearance);
`--check` verifies the meaning against that occurrence and reports roots with no picture.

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

Object library (`prims_obj.py`, every object takes `at`, `scale`, `ang`, `flip`, `w`, `col`;
local frame ≈ -50..50): clock(time) hourglass(top) sun(rays, half) moon moon_phase(phase)
cloud(dark, rain) bolt star_sky(pts) tree(fruit, roots) sprout(stage 0-2, seed) flower
grass(n, gap, h, ear) mountain(flag) island volcano river(from, to, w0, w1, bend) wave
drop drops(pts) fire(logs) candle(glow) bulb(on) key lock(open) coin(stack) coin_face
moneybag tag gift bread(broken) knife sword spear shield helmet hammer gavel nail stake
axe pickaxe hoe shovel pen brush scissors paper(lines, seal, fold) scroll envelope tablet
flag signpost wheel(spokes, spin) helm gear(teeth) bridge cup(steam) pot(steam) bottle
bandage bowl(food, steam) jug(level) eye_small magnifier telescope ruler square_tool
thermometer(level) tombstone city tent temple altar chair bed ladder(h) stairs(n, step)
target(arrow) ballot crown chain(a, b, n, broken) knot(col2) thread(pts) weave globe
sphere umbrella mask(sad) die gem nut bone spine ear nose_breath footprints(pts, n,
scale, gap) cane(at, to) baby egg(cracked) crowd(n, rows, gap, cols, happy) sheep wolf
mouse ox bird fish owl boat(sail, rudder) cart_wagon sack pile(rows, r) bow(arrow)
megaphone trumpet note(heads) easel stamp(print) fence(n, gap) well channel orbit(rx, ry,
a0, a1) ringshape(r, fill) poly(pts, fill) curtain(open) cell_room pillar rings fist
brain heart_organ abacus(beads) tally(n) seesaw(tilt) hole pin sieve mirror board lever
cage(open) bundle log drum anchor castle rainbow bell fan(spread) barbell spool trophy
sponge factory lyre coat domino.

`person` extras: mood calm|strain|happy|think|sad|angry|shout|surprise|sleep; dress
(colour), hair long|bun, hat (colour), beard. Pose recipes: kneel = hip 56 above ground,
back foot ~70 behind with `bend: {l_leg: 1, r_leg: 1}`; sit = chair + feet forward with
bend 1; lie = `lean: 90`, hip ~40 above ground, feet ~210 to the left.

Batches: `batches/batchNN.yaml` (multi-doc; meaning/gloss are filled in from the
content JSON by `batches/split.py`); `batches/run.sh NN` splits, checks, renders to
/tmp/bNN and writes a labelled contact sheet (`sheet.py`).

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

## Hard-word pictures (stage 2b)

300 word specs in `specs/words/<id>.yaml` (`kind: word`, `chain:` required, `root:` = content
rootId or absent for rootless words). Authoring flow:

```
batches/run_words.sh NN          # split batches/words-batchNN.yaml, check, render /tmp/wNN, sheet
python3 batches/publish_words.py /tmp/wNN/words   # copy webp → Resources/Pictures/words/, rebuild words-manifest.json
```

`words-manifest.json`: `{version, kind: word-pictures, size, count, words: [{id, file, chain, idea, root?}]}`
in content order. `--check` on a word: id exists in words/looseWords, file name = id, chain present with
"→" and ≤ 30 Chinese characters, root = content rootId, idea present. Selection rationale:
`words-selection.md`.
