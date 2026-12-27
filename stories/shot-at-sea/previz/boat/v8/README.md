# Miss Alma v8: relightable Blender scene

Open `miss_alma_boat_v8.blend` in Blender 4.2 or newer. Keep it inside this folder: textures load from `../textures/`, prop maps from `maps/`.

## What is in it
- **Boat**: the v7 geometry with tileable PBR materials. They are box-projected in world space, so no UVs are needed and a part can be moved or resized without stretching. Materials are `v8_*`: change a texture once and every surface that uses it updates.
- **PROPS** collection: 26 generated meshes (Tripo), one `prop_*` empty each. Move, rotate or scale the empty.
- **LIGHTS** collection:
  - sun, angle 1.5 deg, warm;
  - salon, dinette, wheelhouse and forward cabin lamps (points);
  - porthole daylight (areas).
  - Each light is a separate object: change its energy or colour, or delete it.
- **World**: Nishita sky. In the World node tree, `sun_elevation` and `sun_rotation` set the time of day; also rotate the `sun` light to match.
- **Sea**: `v8_sea`, an Ocean modifier. Wave height is set by `wave_scale`, chop by `choppiness`. Animate `time` for moving water.
- **CAMERAS** collection: one camera per storyboard frame. Each camera stores the exposure it was rendered with as a custom property: Render > Color Management > Exposure.
- **Render**: Cycles, AgX, denoise on. 48 samples was enough for these stills.

## Rebuild
```
blender -b v7/miss_alma_boat_v7.blend -P dress_v8.py -- <boat folder> [samples] [camera,camera]
```
Run it from `stories/shot-at-sea/previz/boat`. Placements, lights and cameras are all in `dress_v8.py`.

## Known gaps
- The wheelhouse back wall still has the v7 door and window cut-outs overlapping. Frame 16 needs a layout change there.
- There is no fridge mesh: the fridge is a textured box.
- The fishing rods are still plain lines.
