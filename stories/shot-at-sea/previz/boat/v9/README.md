# Miss Alma v9

`miss_alma_boat_v9.blend` is self-contained: every texture is packed inside, so it opens anywhere without pink surfaces. Blender 4.2 or newer. Render with Cycles.

Same layout as v8 (collections LIGHTS, PROPS, CAMERAS; sea with an Ocean modifier). New in v9:
- scanned CC0 textures from Poly Haven (`../textures/polyhaven`)
- procedural rust streaks and a waterline band
- rounded edges on every boat part
- dark weathered metal for the rails
- porthole backplates and dogs, conduits and baseboards
- a camera look in the compositor: glow, slight lens distortion, vignette, grain, yellow-green interior grade

Rebuild: `blender -b v7/miss_alma_boat_v7.blend -P dress_v9.py -- <boat folder> [samples] [camera,camera]`
