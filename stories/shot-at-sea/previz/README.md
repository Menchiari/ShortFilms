# Shot at Sea: previz v2

Blender blocking of the 11 shots (11:02), redone from the notes on v1: legible staging, a heavy 35mm camera, the
Midjourney frames as the setups, actors in clear colors, real physics.

- `shot-at-sea_previz_review_v2.mp4`: the whole film with the beats as captions. For review.
- `v2/clips/`: clean clips, no text, 864x370 (21:9), 24 fps, 30 s or less, each cut on a beat; `v2/clips.md` lists them.
- `build_set_v2.py` turns `set.blend` into `set_v2.blend` (enclosed wheelhouse, mannequins, sunlight, underwater fog).
  `shots_v2.py` stages and renders a shot (EEVEE): `blender -b set_v2.blend -P shots_v2.py -- SH040 <dir> [sheet|open]`.
  `finish.py <render_dir> v2` cuts the clips and the review.

## Who is who

| Color | Who |
|---|---|
| Red, dark red cap | Ray |
| Yellow | Teddy |
| Blue | Brandt |

The dark nose on each head shows where he looks.

## Camera

Every setup is a 35mm rig: bolted to the boat (the horizon rocks against it), on a tripod on the sand, or floating at
the waterline. It pans, tilts and zooms on eased moves and never flies; the actors walk to the lens for the close-ups.
A shot with two or three setups joins them at its listed seam (the water surface, a muzzle flash, a body crossing).

## The setups

| Shot | Setups |
|---|---|
| SH010 | tripod on the sand by the bales; at the surface, a floating camera far off the stern |
| SH020 | bolted aft of the wheelhouse at upper-deck height: Ray at the rail at right, the cockpit below at left |
| SH030 | the salon's aft corner: Brandt left at the table, Teddy right under the porthole |
| SH040 | bolted on the bow tip looking aft; under the starboard side for the plunge |
| SH050 | in the hand-high gap under the teak, at the waterline; under the stern for the struggle |
| SH060 | floating at water level off the platform's port end, looking along the teak to the dive ladder |
| SH070 | high on the upper deck, straight down into the cockpit |
| SH080 | across the salon table from the galley |
| SH090 | low in the cockpit, Ray on the ladder in profile; at the top of the ladder looking down |
| SH100 | inside the wheelhouse from the starboard side, the port windows and the smoke behind him |
| SH110 | stern rail on the wake; inside behind the helm; the crane up over the roof to the two lights |

## Using it as a reference

Use the clips for camera, framing, blocking and timing. The shapes, colors and light are placeholders: the look comes
from the prompt and the style frames. If a reference video pulls the generation toward boxes, use the clip only to time
and describe the move in the prompt, and do not attach it.

---

# Shot at Sea: previz v1

Blender blocking of the 11 shots (11:02). Camera, staging and timing only.

- `shot-at-sea_previz_review_v1.mp4`: the whole film with the beats as captions. For review.
- `clips/`: clean clips, no text, 1344x576 (21:9), 24 fps, 30 s or less, each cut on a beat. One clip per generation; `clips.md` lists the time ranges and beats.
- `build_set.py` builds the set, `shots.py` renders a shot, `finish.py` cuts the clips and the review. Blender 4.2, Workbench.
- `set.blend`: the set. To open a shot with its animation: `blender set.blend -P shots.py -- SH040 . open`

## Who is who

| Shape | Who |
|---|---|
| Navy box, olive cap | Ray |
| White round | Teddy |
| Tall black box | Brandt |

A head with a small nose shows where each man looks. Poses are loose on purpose: the actors keep their freedom.

## The boat

MISS ALMA from the 3D model, fixed to the script: open flybridge with no roof, open cockpit, eight-rung ladder at the aft edge of the flybridge, helm with an open windscreen frame and the panel under the wheel, fighting chair, transom door, teak swim platform a hand above the water with a crack in it, dive ladder, keel and props below.

## The shots

| Shot | Beginning | Middle | End |
|---|---|---|---|
| SH010 | 40 ft down, the strobe pulses by the bales | the lashing is cut, we rise with the last bale | through the surface, half under, half over; the boat small on the sea |
| SH020 | Ray's face, the easy lie into the mic | past his shoulder: the bale lands, the stain spreads | back on Ray, closer; he turns the radio off |
| SH030 | the ceiling, his footsteps | the table: sandwiches, the gun, the envelope, circling | Teddy's face as he calls up, friendly |
| SH040 | the keys into his pocket | the count: Teddy's back in front, Ray facing us, Brandt coming deep behind him | the shot, the rail, under the water, under the keel |
| SH050 | at the waterline under the teak, his breath | two terrified men a foot apart; the bubbles leave and come back | face to face under the water; Teddy sinks, the diver looks up |
| SH060 | low on the teak, his hand finds the gun | the first shot; the second shot from three feet | close on his face, the laugh |
| SH070 | straight down: he crawls in and drops | the chair's shadow crosses the deck | the camera comes down as he tears free |
| SH080 | the empty table | the towel, the tape, the scream | close on him eating, crying |
| SH090 | locked on the whole ladder: two rungs, he falls back | the rope; he faints and hangs; red light | close on rung six, then over the top, under the sky |
| SH100 | behind his shoulder: nothing works | the wires, the engines catch | the screen, home, his head on the wheel |
| SH110 | low on the green wake, forward and up | close on "One" | through the windscreen: two lights; the camera cranes up and back, too far to tell who they are |

## Using it as a reference

Use the clips for camera move, framing, blocking and timing. The shapes, colors and flat light are placeholders: the look comes from the prompt and the style frames, never from these renders. If a reference video pulls the generation toward grey boxes, use the clip only to time and describe the move in the prompt, and do not attach it.
