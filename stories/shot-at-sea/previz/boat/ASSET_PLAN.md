# Miss Alma: asset plan for a photoreal rebuild

Base: Blender model v2 (`build_boat_v2.py`), a 40 ft 1960s-70s sport-fisher, shape from Leonard's Midjourney boat
without the tower (`lookbook/boat/ref_sportfisher_mj.webp`), proportions from `ref_evamarie.webp`, `ref_bandit.webp`.
Sources read: screenplay draft 16, `lookbook/refs/frame05` to `frame17`, `look_frame_v1`, the three boat refs.
Status: plan only. Nothing generated, no credits spent.

## 1. Decisions for Leonard first (they change the asset list)

| # | Conflict | Where | Options |
|---|---|---|---|
| D1 | Helm inside an enclosed wheelhouse (windows, roof) vs open flybridge | Frames 10, 14, 15 show an enclosed wheelhouse. Screenplay: wheel, radio, hot-wiring and the ending on the open flybridge (lines 36, 366-388) | a) open flybridge, frames 14/15 restaged up top; b) enclosed flybridge (a hard top with side curtains/windows); c) hot-wiring at the lower helm in the salon (frame 16 fits it), ending on the flybridge |
| D2 | Boat condition: screenplay "rails polished, teak oiled" (line 38, Ray's pride) vs MJ boat rust-streaked and run-down | Screenplay vs MJ boat, frames 07, 09, 11, 12 | a) cared-for but old: faded gelcoat, crazing, clean teak and steel; b) neglected: rust streaks, grey teak, as MJ; c) mixed: hull worn, everything Ray touches kept (teak, rails, helm) |
| D3 | Flybridge ladder: "eight steel rungs, straight up" vs inclined ladder | Screenplay lines 36, 318, 348-364 vs MJ boat and Eva Marie | a) vertical 8-rung (harder climb, rope scene reads clearer); b) inclined, as MJ |
| D4 | Length | Screenplay line 9 | DECIDED 2026-12-26: bigger, with a larger lower deck (Leonard). Model v3: 48 ft, galley-down lower cabin from frame 06 |
| D5 | Electronics: frames 14, 15, 16 show colour GPS plotters (1990s-2000s); 1984 means Loran-C, paper or flasher depth sounder, monochrome CRT at most | Frames 06, 14, 15, 16 | a) period-correct 1984 gear (recommended); b) keep the frames' look |
| D6 | Pistol: revolver in frames 10, 12 vs "slides the magazine in" (semi-automatic) | Screenplay line 96 | Hand prop, not a boat asset; decide when the shots come |

Frames 07, 09, 11, 12 and 13 still show the earlier trawler/workboat (steel posts, wooden bulwarks, boom rigging).
Their wear language (rust, scuffed paint, wet wood) can carry over; their structure does not fit the sport-fisher.
`look_frame_v1` already shows a sport-fisher with a flybridge: it matches the new boat.

Also fixed in the next model: the screenplay has **two engines and two propellers** (lines 176, 368); v2 has one.

## 2. Method (the cheapest route to the same result)

- **Structure in Blender** (hull, decks, cabins, ladder, platform, rails): it needs exact dimensions for the blocking
  (eight rungs, a hand-high gap under the platform, headroom). AI meshes come out as closed, generic shells with no
  interior and wrong proportions: the earlier `lookbook/boat/miss-alma_3d_v1.glb` was a modern yacht. Free, my time.
- **Props from Higgsfield 3D**: for each prop, first one clean isolated product image (an image model, about 1.25
  credits a picture), then image-to-3D. Hunyuan 3D v3.1 (single view) **12 credits**; Meshy 7 **38 credits**;
  Meshy text-to-3D **29.5 credits** (quotes of 2026-12-26, free preflight). Plan on Hunyuan; Meshy only where
  Hunyuan fails. Each generation is approved separately, as always.
- **Materials in Blender**: procedural shaders plus CC0 photo textures (Poly Haven, ambientCG; whether this server
  can download them: I don't know until I try). Wear painted per D2.
- **Hero close-ups modelled by hand**, not generated: the ladder rungs, the open helm panel with torn wires, the
  teak crack, the transom door, the dive ladder. The camera touches these in the script; generated meshes don't
  hold up in close-up.

Cheaper alternative worth weighing: a mid-detail model (structure plus the main props, flat materials) rendered
from each shot's camera, then a Seedream or GPT image edit turns each render into a photoreal start frame.
Same angles and continuity; far fewer days of texturing; the look stays with the image model, as the previz rule
already says. Full photoreal in Blender pays off only if the renders themselves go into the film.

## 3. Assets

Method: **B** = Blender model, **H** = Higgsfield image-to-3D, **T** = material/texture. Hero = seen up close or
touched in the screenplay.

### 3.1 Hull and underwater (frames 08, 12; screenplay lines 164-176, 235-245)

| Asset | Method | Hero | Notes |
|---|---|---|---|
| Hull with keel, boot top, rub rail | B, T | yes | Round-bilge 60s-70s shape; gelcoat crazing, chalking, rust streaks from fittings (D2) |
| Bottom paint with barnacles and weed | T | yes | Ray "scrapes barnacles every month": light growth only |
| Twin shafts, struts, propellers, rudders | B (prop H optional) | yes | Ray swims under them (line 176) |
| Through-hull fittings, exhaust ports at the transom | B | no | Black diesel smoke from the exhausts (line 368, frame 15) |
| Swim platform underside, brackets | B, T | yes | The hand-high air gap, the crack in the teak (lines 180, 198) |
| Dive ladder (folding, stainless, flat treads) | B | yes | Frames 08 and 12; Ray hooks the bottom rung (line 231) |

### 3.2 Exterior decks

| Asset | Method | Hero | Notes |
|---|---|---|---|
| Foredeck, anchor locker hatch, bow pulpit | B, T | no | Teak plank pulpit |
| Anchor (Danforth type), chain, bow roller | H (anchor), B (chain) | no | "Anchor chain roars out" (line 113) |
| Bow rails, stanchions | B | no | Polished or pitted stainless (D2) |
| Trunk cabin with round bronze ports | B, T | no | Ports match frames 06, 17 |
| Deckhouse: windows, windshield, aft salon door | B, T | yes | Frame 16 doorway; Brandt comes out of it (line 144) |
| Cockpit teak sole, covering boards, scuppers | B, T | yes | Cigarette burn, brown water, blood (lines 64, 66) |
| Transom with transom door | B | yes | Ray crawls through it (line 288) |
| Rod holders (gunwale), rocket launcher on hardtop | B | no | Instanced |
| Fishing rods with reels | H (one rod+reel), instanced | no | Gold reels as MJ and Eva Marie |
| Fighting chair | H | yes | Its shadow is a clock (line 300) |
| Fish box hatch, gaff, buckets, cooler (80s), life ring | H | no | MJ cockpit clutter |
| Dock line coil | B (curve) | yes | Ray ties it around his chest (line 348) |

### 3.3 Flybridge (D1 decides the enclosure)

| Asset | Method | Hero | Notes |
|---|---|---|---|
| Flybridge deck, rails, ladder opening | B | yes | Ray rolls over the top (line 364) |
| Ladder, 8 rungs (D3) | B | yes | The rope scene: every rung seen |
| Helm console with gauges and two ignition switches | B, T | yes | Pried open, torn wires (lines 191, 368; frames 14, 15) |
| Torn wiring bundle | B (curves) | yes | Stripped with teeth |
| Stainless wheel, twin throttles and shifts | H | yes | Frame 15 has a wooden spoked wheel: D1/D5 |
| Helm chair(s) | H | yes | Ray hauls himself into it (line 368) |
| VHF radio with mic and coiled cord | H | yes | Lines 45, 70, 372 |
| Loran-C receiver, flasher depth sounder (D5) | H | no | 1984 gear |
| Hard top, radar dome, VHF whip antennas | B (dome H optional) | yes | "The radio antenna against the stars" (line 318) |
| EPIRB, orange, in its bracket on the hard top | H | yes | Line 378 |
| Outriggers (optional) | B | no | `look_frame_v1` has them; MJ boat does not |

### 3.4 Salon and cabin below (frames 06, 16, 17; screenplay lines 74-121, 302-310)

| Asset | Method | Hero | Notes |
|---|---|---|---|
| Interior shell: wood panelling, ceiling, sole | B, T | yes | Panelling from frame 17, stained ceiling from frame 06 |
| Red vinyl dinette and table | B, T | yes | Frame 17; galley table (line 78) |
| Couch with cushion | B, T | yes | Ray screams into the cushion (line 306) |
| Galley: sink, two-burner stove, small fridge | H (stove, fridge), B (counter) | yes | Water from the fridge (line 306) |
| Lower helm with chair (frame 16) | B + H chair | no | Wheel, gauges, electronics on the walls |
| Electrical panel, breaker box | H | no | Frames 06, 16 |
| Overhead lamp, porthole lamp | H | no | Frame 06 |
| Wall clutter: papers, newspaper clippings, shelves | T (photo cards), H (a few objects) | no | Frame 06 |
| Companionway steps | B | no | |

### 3.5 Cargo and story props (on the boat, not in anyone's hands)

| Asset | Method | Hero | Notes |
|---|---|---|---|
| Three black bales with lashing | H | yes | Lines 22, 64, 400 |
| Radio homing transmitter (black cylinder, whip antenna) | H | yes | Taped to the top bale |
| Hand-held receiver with folding antenna | H | yes | On the galley table (line 78) |
| Cinder block with lashing | H | no | The seabed opening |

Hand props carried by actors (pistol, envelope and bills, dish towel, tape, sandwiches, dive gear, knife) stay with
the video generations: they are not boat assets. The 1934 snapper boat is a separate asset, outside this plan.

## 4. Order of work and cost

| Step | What | Credits |
|---|---|---|
| 0 | Leonard decides D1 to D5 | 0 |
| 1 | Model v3: twin props, D1, D3, D4 applied; blueprint v3 to match | 0 |
| 2 | Structure at full detail: bevels, fittings, hero pieces by hand | 0 |
| 3 | Props: about 25 Higgsfield props (sections 3.2 to 3.5, H rows), each image (about 1.25) + Hunyuan mesh (12) | about 330 (Meshy route about 980); each one approved separately |
| 4 | Materials and wear (D2) | 0 |
| 5 | Test renders from the MJ frame angles, compared side by side with the frames | 0 |

Rendering: Cycles on this server's CPU is slow at film resolution; how fast it renders on Leonard's PC or Mac
depends on its graphics card, which I don't know.
