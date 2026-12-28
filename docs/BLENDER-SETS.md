# Blender sets: from Midjourney frames to a relightable set and lens-matched frames

Use it when a location returns in several shots and must stay the same from every angle.
For one shot from one angle, a single generated image is cheaper: skip this.
Worked example: `stories/shot-at-sea/previz/boat/` (Miss Alma, v1 to v18).

## The chain

| # | Step | Output | Cost |
|---|---|---|---|
| 1 | References: Leonard's Midjourney frames plus photos of the real thing | `lookbook/refs/` | free |
| 2 | Structure in Blender, real dimensions, driven by Python | `previz/<set>/v1/` | free |
| 3 | Props: isolated product image, then a mesh | `props/<name>.png`, `.glb` | image 1.25 + Tripo 9 credits each |
| 4 | Surfaces: free scanned textures first, generated plates for hero surfaces | `textures/` | free, or about 2 per plate |
| 5 | Age: dents, repairs, stains, drips, decals, clutter | next `vN/` | free |
| 6 | Light: every practical is a real light; one scene per time of day | in the `.blend` | free |
| 7 | One camera per animatic setup, one render each | `vN/<shot>.png` | free |
| 8 | AI pass: render for content, Midjourney frame for lens | `vN/ai/` | Seedream 5.5 1.5, Sunburst 2 per frame (2k, 21:9) |

Prices checked on 2026-12-27/28. Every spend follows rule 1 in `CLAUDE.md`: free preflight, exact list,
Leonard's approval. One ledger file per set (`CREDITS_<date>.md`): job ids and running total.

## Rules that decide if it works

**Structure**
- Settle the real type of the object with real photos and dimensions before modelling. On Miss Alma the wrong
  boat type cost several versions.
- Model structure in Blender. Generated meshes are for props only: they come as closed shells, with no
  interior and unreliable proportions.
- A prop the actor touches or the camera sees close (ship wheel, chair) is modelled in real parts, not generated.
  Example: `wheel_v19.py`.
- One unit system, one origin, one helper from set coordinates to Blender (`P(x, y, z)` in `refit_v18.py`).
- Bevel every edge. No two faces in the same plane: run `zfight_check.py`.

**Realism** (what separated "3D model" from "photo" on Miss Alma)
1. Small things in quantity: ropes, cables, cups, papers, tools, debris along the floor edges. Without them the
   set reads as a miniature.
2. No visible texture repetition: large unique plates, or tiles broken up by noise in world space.
3. Wear with a cause: rust below fastenings, drips below openings, dirt in corners, worn paint where hands go.
4. Muted color. One shared node group fades and ages every surface (`AGE_salt_and_fade`), a second one ages
   paper (`AGE_paper`). Two value nodes, FADE and SALT, control the whole set.
5. Frames around every window, thickness on every panel, dark real metal. Dirty glass: grime grown in from the
   frame, dried spray rings, wiper arc, real drops outside (`glass_lens_v22.py`, one DIRT value).
6. Cloth, nets and jackets are simulated against the set, never placed as flat shapes.

**Sea and horizon**
- Water past the modelled waves must reflect the sky (`v23_sea_far` in `fixes_v23.py`): a matte sheet draws a dark band
  at the horizon. The last kilometers fade into the sky. Check the horizon in every light: day, sunset, dusk, night.

**Compare and lens**
- Render the set from the same camera as his Midjourney frame, put both side by side, list every difference, fix the
  biggest first. Shapes and proportions (window size, wall thickness) before color.
- Vintage Canon FD look (`lens_v24.py`). Lens first, effects last: no stacked glows, no warm filter, no lifted blacks.
  - Camera: depth of field on, f/1.2 to 1.4, eight blades, one clear plane of focus. `fd_barrel` cuts the beam at the
    edges (dark corners, cat-eye blur) and follows the active camera; Clip Start 12 mm puts it on, 30 mm takes it off.
  - Compositor node `CANON FD LENS`: deep blacks, cream mids, blue and rust kept apart, quiet yellow, soft corners, thin glow.
  - Measure blacks, mids, highlights, corners and saturation against his frame, then tune.
- Film dust and scratches: node `FILM DUST`. Off (0) unless Leonard asks: dirt is not lens character.
- Screens: property `SCREENS` on each scene turns them all up or down.

**Light**
- Anything lit at night (bulb, screen, button, ship light) has its own area light.
- Times of day are scene copies in the same file (day, SUNSET, DUSK, NIGHT, UNDERWATER). The set is shared:
  one fix reaches all of them.
- Exposure, grade, sun direction and scene are stored on each camera, so every angle renders the same way twice.

**Files**
- Each version is a script that opens the previous `.blend` and saves the next. Replaced objects are hidden,
  never deleted.
- Packed `.blend` under 95 MB (the hook's limit). To slim: thin dense meshes, HDRI as DWAA EXR, relief and
  roughness maps smaller (`slim_blend.py`). Trial builds go to `_local/`.

## Working loop

1. Build without saving the final file (`nosave`), about a minute.
2. Render all cameras at 40 percent, 8 samples, into one contact sheet. LOOK at it next to the references.
3. Write down what is wrong, fix the cause in the script, repeat.
4. Framings live in one list (`shots_v18.py`): retry them with the word `shots`, no rebuild.
5. Only then: final build, full-size renders, commit, push.

One Blender render at a time: two large ones together ran out of memory (15 GB).

Commands, run from the set's folder:

```
B=<blender 4.2 folder>/blender
$B -b v17/miss_alma_boat_v17.blend -P refit_v18.py -- "$PWD" nosave
$B -b _local/v18_work.blend -P render_v18.py -- <out_dir> 8 sh040,sh090 40 shots
$B -b v17/miss_alma_boat_v17.blend -P refit_v18.py -- "$PWD"
$B -b v18/miss_alma_boat_v18.blend -P render_v18.py -- <out_dir> 14 sh040
```

Blender for a cloud session: https://download.blender.org/release/Blender4.2/ (4.2.23 used). Free textures, models
and skies: https://polyhaven.com (CC0).

## AI pass

- Two images, one job each. Image 1 is the Blender render: camera, layout, props, light. Image 2 is that shot's
  Midjourney frame: lens, film stock and grade only.
- Name the objects that must stay, per angle. Say what must not come from image 2: people, set, composition.
- One frame per model per shot. A second try is a new request.
- Sunburst takes the lens strongly (soft edges, vignette, glow) and adds rust and peeling paint. Seedream 5.5 stays
  closer to the render, with less lens, and can add black bars.
- Submit at most 8 jobs at once. Upload links expire: ask for them when the render is ready.
- Leonard picks the image models. Generations go into the project's `REFS` folder, one subfolder per set version.
- The render decides consistency between angles. AI frames can drift in small details: check each one against
  its render before using it as a start frame.

Prompt, per shot (replace the brackets):

```
Turn image 1 into a real 35mm motion picture frame of a real place. Keep image 1 exactly: the same camera position, framing, horizon, geometry, light direction, and [OBJECTS TO KEEP], all in the same place. No people. Take only the photography from image 2: its wide anamorphic lens character, soft smeared edges and corners, slight barrel distortion, dark vignette, warm halation around highlights, faded color and film grain. Do not copy the people, the set, the objects or the composition of image 2. Real worn materials, nothing glossy, nothing new or clean. No text added, no borders.
```

## Starting a new set

1. Make `stories/<slug>/previz/<set>/` and collect the references. List every shot that uses the set.
2. List the props per frame and the cheapest source for each: Blender, Poly Haven, then Tripo. Send Leonard the
   list with the total before any spend.
3. Copy the helpers from the example (`refit_v18.py`, `render_v18.py`, `shots_v18.py`, `zfight_check.py`).
   Their object names belong to the boat: adapt them, do not run them as they are.
4. Follow the chain and the loop above.
