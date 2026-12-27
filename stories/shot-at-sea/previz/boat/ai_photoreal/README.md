# Photoreal tests (2026-12-27)

Image-to-image tests: a Blender render (v9 pass 10) plus its reference, asked to become a real 35mm photograph
while keeping the camera, the boat and every prop. Seedream 5.5 (2k, 1.5 credits) and GPT Image 2.6 (1 credit).
Higgsfield project "PITCH Shot at Sea", folder REFS.

| File | Model | Render | Reference | Job |
|---|---|---|---|---|
| ext_quarter_seedream55_T01.png | seedream_5_5 | v9/v9_ext_quarter.png | lookbook/refs/leonard_ref_sportfisher_exterior.webp | eb0b5382 |
| ext_quarter_gpt26_T01.png | gpt_image_2_6 | v9/v9_ext_quarter.png | lookbook/refs/leonard_ref_sportfisher_exterior.webp | 7c53b046 |
| cockpit_seedream55_T01.png | seedream_5_5 | v9/v9_cockpit.png | lookbook/refs/plate_miss-alma_aftdeck_v1_a.png | 23c7c23a |
| cockpit_gpt26_T01.png | gpt_image_2_6 | v9/v9_cockpit.png | lookbook/refs/plate_miss-alma_aftdeck_v1_a.png | 1c29071a |
| frame06_seedream55_T01.png | seedream_5_5 | v9/v9_frame06.png | lookbook/refs/frame06_empty_walls_sunburst_A.png | 61ebbc5d |
| frame06_gpt26_T01.png | gpt_image_2_6 | v9/v9_frame06.png | lookbook/refs/frame06_empty_walls_sunburst_A.png | ebf294f4 |

## T02: from the rebuilt v10 boat

| File | Model | Render | Reference | Job |
|---|---|---|---|---|
| ext_ref_seedream55_T02.png | seedream_5_5 | v10/v10_ext_ref.png | lookbook/refs/leonard_ref_sportfisher_exterior.webp | 600a81f7 |
| ext_bow_seedream55_T02.png | seedream_5_5 | v10/v10_ext_bow.png | lookbook/refs/leonard_ref_sportfisher_exterior.webp | 9923898c |
| ext_quarter_seedream55_T02.png | seedream_5_5 | v10/v10_ext_quarter.png | lookbook/refs/leonard_ref_sportfisher_exterior.webp | ed5ceaf1 |
| cockpit_seedream55_T02.png | seedream_5_5 | v10/v10_cockpit.png | lookbook/refs/plate_miss-alma_aftdeck_v1_a.png | 641bec72 |

Prompt (the kept-objects list changes per angle): Turn image 1 into a real 35mm film photograph of a real boat. Keep image 1 exactly: the same camera angle, framing, horizon height, boat shape, hull sheer, round portholes, canvas hardtop, six fishing rods, ladder, life ring, buckets and crates, anchor chain, every rust streak, patch and scuff in the same place. No tower, no chair, no people added. Take only the photographic quality from image 2: natural low afternoon sun, slightly faded film colour, soft haze at the horizon, real broken choppy sea with dull green water and small sharp glints. Real wood planking under old brush-painted white paint, chalky and uneven, rust bleeding from fastenings, salt stains, worn varnish, sun-bleached canvas. Fine film grain, slight lens softness toward the corners, muted contrast, nothing glossy, nothing polished.
