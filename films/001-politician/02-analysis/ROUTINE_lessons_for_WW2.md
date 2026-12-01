# ROUTINE: what worked, for the WW2 feature

Lessons from the AI short ROUTINE (film 001, repo `Menchiari/ShortFilms`), written for the WW2
feature's pipeline. It adds checks to that pipeline. It does not replace any stage of it.

Same tools: Seedance 2.5 on Higgsfield, elements, start frames, extensions, DaVinci Resolve.

How to read it, cheapest first:
- **Every session:** Part 1 (core rules) and Part 2 (checklists). About 2 pages.
- **When a shot type comes up** (crowd, gunfire, vehicle, insert, dialogue): the matching section
  of Part 3.
- **When you need proof or a precedent:** Part 5, the shot ledger.

Labels: **[FACT]** comes from a rating, a note by Leonard, or the final timeline.
**[INFERENCE]** is reasoning that ROUTINE did not test. **[WW2]** is a ROUTINE fact applied to
WW2 material, not tested on it.

---

## The record in numbers [FACT]

| | |
|---|---|
| Shots planned | 104 |
| Take records | 428 (about 390 paid generations, the rest free post fixes) |
| Credits recorded | 8,486 |
| Takes on the final Resolve timeline | 98, covering 84 shots |
| Credits on those 98 takes | 2,444 (29% of spend) |
| Credits per shot that reached the film | about 101 |
| Credits on shots that never reached the timeline | 751 (9%) |
| Shots won by their first and only take | 13 of 84 (15%) |
| Average rating, T01 / T02 / T03 to T06 | 2.54 / 3.42 / 3.3 to 4.1 (297 takes, review of 2026-11-20) |

Keep rate by method (takes on the timeline / takes made):

| Method | Kept | Rate |
|---|---|---|
| `omni_reference` (text + elements) | 75 / 322 | 23% |
| `t2v` | 9 / 27 | 33% |
| `video_extension` of an approved take | 12 / 26 | **46%** |
| `video_edit` | 2 / 9 | 22% |
| `omni_reference` with a start frame | 8 / 39 | 21% |
| `omni_reference` without a start frame | 67 / 283 | 24% |
| 480p | 78 / 332 | 23% |
| 720p | 21 / 83 | 25% |

What these numbers say:
- **720p does not raise the keep rate.** It costs 2.3 times as much per second. 2,239 credits
  of 720p takes never reached the cut (26% of all spend), including 238 on eight S02 first takes.
- **A start frame does not raise the keep rate by itself.** It locks composition: right when
  the frame is right, wrong when it is not.
- **Extending footage Leonard already approved has the best keep rate of any method.**
- **Prompt length does not predict the result.** The median is about 1,000 words for kept and
  rejected takes alike. S08 SH040 grew from 1,120 to 1,782 words and still failed.
- **The keep rate rose as the rules piled up.** 2026-11-18 and 19: 43 of 217 takes kept (20%).
  2026-11-23: 15 of 30 (50%).

Data caveats:
- The timeline is the `.drp` committed on 2026-11-24.
- The timeline holds S05 SH110 T13, but the notes say Leonard chose T12.
- S06 SH030 to SH050 were approved in notes but are not on the timeline.
- The timeline uses some originals instead of their free-fixed versions.
- About 20 takes were Leonard's own Higgsfield UI runs. Their credits are inferred.

---

## Part 1. Core rules

Each rule has the ROUTINE evidence behind it. Shot ids are in the ledger (Part 5).

1. **Lock casting, wardrobe and key props before the first paid take of a scene.**
   [FACT] The big man was recast on 2026-11-22. Seven shots that already had approved or loved
   takes were regenerated: about 1,000 credits, roughly 40% of S03 and S04 spend. A WW2 feature
   has far more shots per character, so a late recast costs more there.

2. **A reference is copied, not read.** [FACT] Whatever an image or clip shows comes back:
   - its place, its camera height and angle, its people, its street furniture, its grade;
   - "color only", "surfaces only", "not its framing" and "do not copy" do not stop it.

   Examples: palette images brought a city street into the desert (S02 SH080 T03). A location
   image brought traffic lights (S08 SH040). Frames of other shots brought their crowds and a pole
   (S08 SH040 T05 to T07). An interior image brought minarets through the windshield (S02 SH060
   T01).

   **Rule:** open every reference before the preflight. It goes in only if what it shows is what
   the shot needs. In ROUTINE, removing a reference fixed a shot 10 times; adding one helped only
   when it showed the exact target frame.

3. **No animatic or previz clip as a video reference.** [FACT] Line drawings included. Their
   boxes, mannequin bodies, stiff arms and timing come back:
   - S02 SH030, SH100, SH200;
   - S05 SH020, SH110;
   - S06 SH010, SH030, SH060;
   - S07 SH030;
   - S08 SH040;
   - S09 SH010, SH020, SH040;
   - S10 SH010.

   Most winners used no guide. An animatic composition enters only as a photoreal start frame
   made over its frame (S07 SH080 T03, S08 SH010 T03: "exactly the animatic composition, but
   realistic").

   Narrow exception: a guide can carry timing or path only when every place in its frame has a
   real image and the objects are drawn at their true size (S02 SH030 T03, S05 SH080 T06).

4. **The best place lock is a frame from an approved take of the same place.** [FACT] S09 SH110
   T04, S09 SH050 T07 and S07 SH030 T02 got their place from one.

   Build a map of each location first: the camera positions and facing of approved takes, plus
   one approved frame per direction. ROUTINE's lowest scenes (S08, S09, averages 2.43 and 2.62)
   had no map, and each session rebuilt the square differently.

5. **Extend before you regenerate.** [FACT] A forward or backward extension of an approved take
   keeps place, face and grade: a 46% keep rate. A backward extension ("prequel") adds a beat
   before a loved take (S01 SH120, S04 SH135, S05 SH010, S08 SH070).

   Limits:
   - An extension inherits every error of its source (S07 SH040).
   - It can break at the tail (S03 SH050 T02: use frames 0 to 92).
   - Focus drifts to moving subjects (S10 SH010).

6. **Change one thing per take.** [FACT] Winners were small edits of the previous prompt:
   - SH120 T08 changed one word, "grin" to "grimace";
   - SH080 T09 is T08 minus the head moves;
   - SH135 T10 is the approved prompt with only the actor swapped.

   A full rewrite lost what the last take had gained (S04 SH060 T05). When Leonard likes an
   accident, rewrite the prompt to describe that accident (S04 SH040 T02).

7. **Two identical failures mean the method is wrong.** [FACT] When a take drifts the same way
   twice, rebuild the inputs around the drift; don't re-roll them (S01 SH020 T05 to T06).

   **Stop-loss** [INFERENCE from 751 credits on shots that never reached the film]: after three
   paid takes fail for the same cause, stop. Change the method (start frame, extension, post) or
   ask Leonard whether the shot is needed. S08 SH040 burned 168 credits over 8 takes before
   "I give up".

8. **Draft at 480p with `draft: true`.** [FACT] Most winners are 480p. Go to 720p only to finalize
   a proven prompt. Notes on finalizing:
   - Finalizing a draft (`draft_job_id`) reproduces it frame for frame.
   - It renders at 1080p and charges 16 credits per second, whatever resolution you ask for
     (S02 SH110 T02: 96 credits).
   - A take sent without the flag can never be finalized (S05 SH030 T02, S03 SH020).
   - Image inputs with no video reference refuse the flag.

   Keep takes 4 to 6 s. The cut often uses about 2 s.

9. **Every second carries an action.** [FACT] Every shot needs an event, and its subject must be
   big enough to read. A hold where nothing happens was rejected unless the frame is
   breathtaking (S01 SH020 T04). A start frame alone tends to give a static hold (S02 SH010 T01,
   T04).

10. **Behavior beats description.** [FACT] A person with a concrete goal in the moment reads alive.
    Ways that worked:
    - Give intent a physical task: the case moves to the far hand, eyes on a phone, the shoulder
      hides the face.
    - Fear and reluctance read human. A cold, competent tactic reads like a videogame (S06 SH020
      T01 vs T05, S05 SH140 T01).
    - Under-specify movement: "plain, natural fast walk" beat step-by-step mechanics (S04 SH060
      T04).
    - Seedance defaults to theatrical. Ask for "natural and restrained, never exaggerated",
      "underplayed, as if caught by a hidden camera", "head stays almost still" (S04 SH080, S08
      SH060 T05).

11. **Real time, not slow motion.** [FACT] Give the whole event a time ("well under one second"),
    plus "real-time speed, like handheld news footage, no slow motion, no speed ramp" (S04 SH070
    T02). Detailed mechanics (a gun slide, a shell, each knee and heel) invite the slow-motion
    close-up look. Describe the mechanism as a blink: "a tiny brass glint gone in a frame" (S06
    SH026 T04).

12. **Say it positively, with a physical cause.** [FACT] Negation primes the thing it names:
    - "never banknotes" gave banknotes (S05 SH090);
    - "a bleeding old man" put blood on a crowd face (S05 SH130 T03);
    - "no sky" failed four times; "his back to a wall 3 m behind him, no gap" got the loved take
      (S07 SH070 T06).

    Negations that held: "Count of cigarettes: one", "no smile, no grin". Use counts only for
    things that could duplicate.

13. **Size against a body or a visible anchor, never in meters.** [FACT] Meters and distances were
    ignored (S02 SH050 T05). Anchors that worked:
    - "longer than his forearm, wider than his face" (S05 SH090 T07);
    - "smaller than the sun disc" (S10 SH010 T09);
    - "no wider than one twentieth of the frame, barely grows" (S02 SH030 T03).

    Every moving object's end position must be reachable at its speed in the time (S02 SH050: a
    town read as a toy because the car would have needed 340 km/h).

14. **Words in the action text get spoken.** [FACT] "Pops" was voiced (S03 SH020 T02). Put sounds
    in the audio line marked as never spoken. List the only spoken words, plus "before it he
    says nothing at all".

15. **Camera words get drawn as objects.** [FACT] "Locked-off on a tripod" put a tripod on the road
    (S02 SH010 T06). Write "static camera".

16. **A real, specific object needs a real photo.** [FACT] A named Walther PPK/S came out as a
    Beretta with a misspelled engraving. A price sign came out building-sized. A one-photo
    helicopter element was copied as a flat "2D sprite" (S08 SH010 T01).

17. **Check every shot against filter risks before the request.** [FACT]
    - Hanging was a listed risk and got blocked (S01 SH010 T02).
    - "Underside, blast, tears, hits" triggered blocks (S02 SH050); rewording passed.
    - S09 SH010 hit 17 blocks.
    - Blocks were refunded. 429 rate-limit refusals were not charged.

18. **Free post fixes before paid retakes.** [FACT] All of these reached the cut:
    - hflip for the wrong screen direction when no text or wound is in frame (S04 SH050, S06
      SH040);
    - a 180-degree rotation for an upside-down point of view (S07 SH050);
    - ffmpeg delogo (S02 SH010 T06_v2);
    - a clean-plate paint-out (S02 SH090 T04);
    - a region swap from earlier frames of the same take (S03 SH050);
    - post crops for a zoom or tilt (S02 SH100);
    - recoil kicks added in post (S08 SH030: rating 3 to 4);
    - one generation split into two shots (S09 SH060/SH080, SH100/SH120).

19. **Seedance drops or freezes a frame at its one-second chunk joins.** [FACT] Fix it for free with
    RIFE interpolation, not frame blends. Leonard: RIFE "perfect", blends "all blended".

20. **The first take is a guess.** [FACT] T01 averaged 2.54. Most of the gain came from Leonard's
    notes, not from method. Most first-take misses were about where people and camera stand
    (73 of the notes are about blocking, geography, angle, distance or height).

    Before the first paid take of a wide or a complex shot, send Leonard a free two-line check:
    where the camera stands, what faces it, what moves, plus the nearest approved frame.

---

## Part 2. Checklists

These plug into the WW2 pipeline where it already writes prompts, quotes credits and reviews
takes.

### Before writing a prompt
- The shot's reason in one line, the material that reason needs, and whether each piece exists.
  Missing material: stop and say so first.
- Casting, wardrobe state and prop versions for this point in the story are locked.
- The location map exists, and there is an approved frame facing this direction (or a
  photoreal start frame approved by Leonard).
- Start from the last approved prompt of this shot, or of the nearest similar shot. Never start
  from a brief's template or an older prompt.

### Before the cost preflight
- Every reference opened and looked at. Anything it shows that the shot must not have: drop it.
- No animatic or previz clip in `video_references`.
- No face element in a crowd shot unless that face must appear. Describe the character in words
  instead.
- Real specific objects (weapons, vehicles, insignia) have a real photo element.
- Filter-risk words checked (violence mechanics, hanging, wounds), with a written fallback.
- Draft flag on, 480p, 4 to 6 s, unless finalizing a proven prompt.
- The request says what this take changes from the last one: one thing.

### After every take (watch at normal speed, with sound)
1. The error is already in a reference: fix the reference.
2. The wrong person acts, a prop is misplaced, lines contradict: fix the prompt.
3. Inputs are right and the defect does not repeat: another take.

Then, in order:
- Can post fix it for free (flip, rotate, crop, paint-out, region swap, RIFE)?
- Can an extension of this take add what is missing?
- Third failure on the same cause: stop-loss (rule 7).

Review order: does it look like a still from a real film, does it match the approved shots
around it, then the checklist.

---

## Part 3. Lessons by shot type

### Crowds and extras
- **Default:** Seedance makes alike middle-aged men in light shirts, in rows, facing the camera,
  doing the same thing. "Muppets", "mannequins", "they all act the same". [FACT]
- **The prompt that fixed it** (S07 SH050 T05, Leonard: "yes I like this crowd. Write it
  down"):
  - a real riot crowd filmed like documentary news footage, packed close;
  - about half women; every face different, named one by one (about 10 named individuals);
  - everyday clothes of many colors; never rows, a wall or a scrum; never two alike;
  - every person with their own action, pace and timing: "each on their own, different place
    and time", "nobody in step", "never still, arms close to the body".
- **Face bleed:** a lead's face element spreads to the extras (S07 SH050 T03/T04, S03 SH050).
  In crowd shots, describe the lead in words.
- **Ethnicity spread:** one named ethnicity can spread to the whole crowd (S01 SH100 T04).
- **Counts drift upward.** State a count and an empty background (S05 SH130, SH110).
- **Adding people:** a `video_edit` on a framing that already works added a crowd and phones
  (S04 SH130 T03, kept).
- **[WW2]** Uniformed groups default to an organized, American look (S01 SH030: police "too
  organized, look American"). "A poorly equipped local force of no recognizable country,
  mismatched uniforms" passed. For soldiers, describe kit and its disorder man by man (helmet
  angle, sleeves, straps, mud, what each carries), and give each man a different task and pace.

### Gunfire, impacts, explosions
- Sniper hits came out as mortar blasts and man-high puffs, and people fell without being hit
  (S08 SH040, never solved, 168 credits). [FACT]
- The kills that read came from the scope's point of view, with the scope and crosshair
  generated in camera and people tiny (S08 SH030 T03). [FACT]
- Debris: "thick chunks" was excessive; "a short, sharp burst, small fragments" was kept (S07
  SH070 T08). [FACT]
- Violence needs beats: the act, the reaction, a pause, the answer. "The answer is too instant"
  at 4 s; 15 to 18 s t2v with an explicit beat order won (S01 SH030). [FACT]
- Casings were drawn as whole bullets with tips (S06 SH026). The fix was to stop describing the
  mechanism. [FACT]
- A jam: "squeeze" wording made the gun fire (S06 SH050 T01). [FACT]
- **[WW2]** The battle film lives here. ROUTINE's only working gunfire was the shooter's point of
  view, inserts and post. [INFERENCE] Plan wide impacts as composites or practical-style
  elements in post from the start, not as generations.

### Vehicles and machines
- Props inside a moving vehicle bounce far too much. Give all the motion to the vehicle: "never
  moves on its own, never slides, never bounces" (S02 SH070 T03). [FACT]
- Braking with weight must be spelled out, then dialed down: "light spray, not a cloud",
  "wiggle about 10 degrees", "stops centered and square" (S02 SH080 T06, loved). [FACT]
- In-car shots: an operator who drifts in position, plus vehicle motion shown on the actor
  (body rock, head sway, light bands, reflections on the glass) (S03 SH020 T04). [FACT]
- A pedal or control layout written out in full worked first time (S02 SH190, SH075). [FACT]
- Direction: "always seen from behind; its front never faces the camera" (S02 SH050 T04). [FACT]
- A lone vehicle on empty ground reads as a miniature (S01 SH100 T01). [FACT]
- Wind on a vehicle: "sways the car, never a strike" (S10 SH010). "The gust hits the car" was
  drawn as a camera jolt. [FACT]
- **[WW2]** Tanks, trucks and aircraft are real specific objects: a real photo element, more
  than one angle if available (the one-photo helicopter came out as a cutout).

### Faces, dialogue, acting
- ACTING TASK blocks with Leonard's inner life as MOTIVE and OBSTACLE, plus subtext per beat,
  won the loved performances (S02 SH090 T02, SH110; S01 SH120 T02; S04 SH110 T07). A flat
  GOAL and TACTIC read flat (S02 SH090 T01). [FACT]
- One word changes a performance. "Mouth corner lifts" gave a smile; "grin" read friendly;
  "grimace" worked (S04 SH080, SH120). [FACT]
- Animal images in the tactic appear in loved takes: "a wild fox planning his escape with guns
  pointed at it" (S04 SH090 T02). [INFERENCE that they caused it]
- Multi-step micro-expressions do not read at 480p. Fewer beats (S08 SH060). [FACT]
- Over the shoulder: "framed on X's face; the other only the back of his head and shoulder, his
  face never seen". Plain "over-the-shoulder" gave a profile two-shot six times (S04 SH110).
  [FACT]
- An eyeline gets fixed by a foreground person: she stands between him and the camera (S09
  SH090 T03). [FACT]
- Accent: state it ("gruff, grouchy American, no foreign accent") (S05 SH030 T02). [FACT]
- The same seed held a performance across small fixes (S05 SH030, S04 SH140). [FACT]
- A better performance with a wrong background is kept and fixed in post (S02 SH090 T04). [FACT]
- `video_edit` does not change a facial expression (S04 SH080 T03). Higgsfield refused a face
  edit as "copyright"; a free region comp fixed it (S03 SH050). [FACT]

### Places and light
- Words alone do not hold a place across shots (S09 SH050 T01, T03, T06). [FACT]
- Clean reads as staged. Good frames are cluttered: rubble at the wall foot, debris, parked
  cars, lived-in surfaces. Aftermath needs debris, and bodies where they fell, not placed (S09
  SH110 review). [FACT]
- The realism paragraph for every place: "a real, lived-in street photographed on location,
  never blocky or simplified:" then the worn surfaces, ending "Nothing looks like a box, a slab
  or a 3D model." [FACT]
- Restrained, neutral, washed light won. Sunset words plus a palette image pushed Seedance to an
  orange graded look (S08 and S09, the lowest-rated scenes). [FACT] Grade in post. [INFERENCE]
- A centered, symmetric one-point perspective with the sun on the vanishing point reads as an
  "AI composition" (S09 SH110 T02). [FACT]
- Backlight, written as an instruction, was liked (S04 SH040): sun behind the scene, dust
  glowing, faces readable from warm bounce. [FACT]
- "Period costume" produced biblical shepherds (S05 SH110 T07). [FACT] **[WW2]** Never write
  "period" or "historical" alone: name the garment, its cut, fabric and wear.
- Never name a real director, film or artist in a prompt. [FACT, Leonard's rule for ROUTINE]

### Camera
- Absolute angles go first: "bird's eye, 90 degrees straight down, no sky, no horizon, no
  vanishing point" (S05 SH020 T10). [FACT]
- "A documentary operator who does not move on purpose" stopped unwanted crash zooms (S05 SH145
  T06). [FACT]
- "Looking around" gives whip pans (S05 SH130 T02). [FACT]
- The model barely travels toward a far subject. A real vertigo move came only from a guide or a
  post crop (S02 SH100). [FACT]
- An image reference locks the camera angle as hard as a start frame. A new angle needs a new
  image (S02 SH010 T06). [FACT]
- Describing an inverted subject can invert the whole camera. Generate upright and rotate in the
  edit (S07 SH040, SH050). [FACT]
- Paths in screen terms: which side, which direction, how big in frame at the start and the end.
  "Toward the camera" alone makes people walk into the lens. [FACT]
- Distance from the lens keeps things off it: "nothing within ten meters below the balcony,
  none close to the camera" (S01 SH010 T04). [FACT] Lens-proximity requests ("land closer to
  camera") mostly did not hold (S05 SH115, S06 SH040). [FACT]

### Text, numbers, small objects
- Exact text: start and end stills, plus a prompt that states the exact frame-0 state (S01 SH020
  T06). Or land on an end_image of real text and dissolve (S09 SH070 T07). Text garbles
  mid-motion. [FACT]
- Adding text to a working take: `video_edit`, spelled letter by letter, "keep everything else
  exactly the same" (S01 SH050 T02, kept). [FACT]
- Small fast objects (a pebble) do not render. Plan a composite (S05 SH080). [FACT]
- Paper: "as light as printer paper, rocking" (S05 SH115). Paper otherwise vanishes, turns to
  smoke or moves stiff like boards (S09 SH110, SH020). [FACT]
- **[WW2]** Documents, maps, letters, insignia, dog tags: real image elements or end frames, and
  text fixed in post.

---

## Part 4. The prompt skeleton that produced the loved takes

The structure of S04 SH110 T07 (rated 5, loved, on the timeline; full text in
`films/001-politician/05-generation/prompts/001_S04_SH110_T07.txt`). Its rules live in
`docs/PROMPTING.md` of ShortFilms. The WW2 pipeline keeps its own prompt format; these are the
blocks that carried the result.

1. **Audio line, first and last:** only the named diegetic sounds and the one line, then "No
   music, BGM, score, instrumental, melody, soundtrack, synth, ambient pad, drone, swelling tone,
   crescendo, musical build or stinger at any moment. No subtitles."
2. **One line per element, with its job and what not to take:** "`<<<id>>>`: the old man's face,
   thinning grey hair, build, dusty charcoal suit with the torn sleeve, white shirt and rust tie
   only, not his pose or background." Elements are written by id only, never as their image job
   in `medias`. Non-element images are named in words.
3. **One sentence:** who, where, what happens, which camera.
4. **Lighting, motivated by a real source:** where the sun is, what is lit, what is in shade, the
   bounce on faces. "Deep brown shadows that keep their detail, never crushed to black,
   highlights that roll off softly, never clipped."
5. **Timeline in whole seconds, no gaps,** one main change per segment, each with size in frame
   and screen side. The last segment states the final frame.
6. **Dialogue:** language once, then each line with its time and a playable verb: "2-5s, the big
   man's line (pinning him to it), low and close, not shouted: {...}". Others: "keeps his mouth
   closed".
7. **ACTING TASK per person:** scene direction, motive, goal, obstacle, tactic, plus "(gaze always
   engaged in the task, never a frozen glassy stare; natural blink cadence)". Silent people get a
   tactic too.
8. **Counts and continuity:** "Count of people: two. Count of briefcases: one, in the old man's
   arms. Nobody else in frame."
9. **The look line, word for word in every shot of the film.**
10. **Audio line again.**

---

## Part 5. Shot ledger

One line per shot: takes (paid generations) / credits / what is on the timeline / what made it
work / what failed before. Credits are as recorded. "Not in cut" means not on the 2026-11-24
timeline.

### S01 Cities around the world (amateur-footage look)
- **SH010** 4 / 64 / T04. The face element was used for the protest signs. Sign distances were
  given in words, and every sign was different. Before: T01 had no element (generic face), T02
  was too clean (identical signs), and in T03 the signs were too near the lens.
- **SH020** 6 / 95 / T06. Start and end stills, and the prompt stated which rows were complete
  from frame 0. Before: the numbers were building-sized, a `video_edit` made an LED sign, T04 was
  a static hold, and in T05 the still and the prompt disagreed.
- **SH030** 4 / 135 / T03 + T04 (15 s and 18 s t2v). Beat order, a scattered police force,
  "local, mismatched, no recognizable country". Before: 4 s was "too instant", and an orderly
  firing line was rejected.
- **SH040, SH080, SH090** 1 each / 12 each / T01. Simple single actions.
- **SH050** 2 / 27 / T02. `video_edit` added a slogan, spelled letter by letter.
- **SH060** 2 / 30 / T02. The crowd is angry from frame 0 and nobody does the same thing. The
  camera jolt is written as a reaction to the blast. Before: a calm crowd that ran together.
- **SH070** 5 / 69 / T05. The nearest row of traffic named vehicle by vehicle, seen from an
  overpass. Before: cars faced both ways, and "four lanes" gave 2.
- **SH100** 4 / 78 / T04 (10 s). The riot around the truck, the grille torn off, an ordinary
  woman. Before: a lone van read as a miniature, and the woman was a stereotype.
- **SH110** 2 / 42 / T02. 10 s instead of 4 s.
- **SH120** 2 / 120 / T01 + T02 (30 s backward extension, loved).

### S02 The drive in (desert, car)
- **SH010** 5 / 108 / T06_v2. A cropped start frame held the towers, and the tripod was removed
  with delogo. Before: static, and the image reference locked the angle.
- **SH020 (covers SH040)** 3 / 65 / T03 (loved). No guide, a separate dog block, the turn
  direction named. Before: the guide's head turn was copied.
- **SH030** 3 / 85 / T03. A guide plus "tiny on the horizon, one twentieth of the frame, barely
  grows". Before: the animatic's boxes were copied.
- **SH050** 3 + 2 blocked / 36 / T05 (used to about 2.3 s). "Seen from behind, front never faces
  the camera". Before: filter words, and the car passed twice.
- **SH060 (covers SH070)** 2 / 40 / T02 (loved). Tight framing, the windshield a blown-out strip.
  Before: minarets in the window, and the case bounced.
- **SH070** 3 / 52 / T03. No guide; all the motion given to the car.
- **SH075** 1 / 28 / T01 (loved). Full pedal layout.
- **SH080** 6 / 88 / T06 (loved). Palette dropped, the desert in words, physics dialed down.
- **SH090** 3 / 78 / T04 (T02 with the town painted out). The inner life as ACTING TASK.
  Before: flat acting.
- **SH100** 10 / 118 / not in cut. The best version needed a guide plus post crops. Before: a
  previz look, an unreal street.
- **SH110 (covers SH130, SH160)** 2 / 114 / T02 (finalized draft, billed at 1080p).
- **SH120** 3 / 42 / not in cut. Fake and dystopian; Leonard: "forget it".
- **SH180** 1 / 15 / not in cut. **SH190** 2 / 56 / T01: full pedal layout.
- **SH200** 3 / 30 / T02. No guide, only the real street image. Before: "atrocious" boxes.

### S03 Main street, crossroads
- **SH010** 1 / 18 / not in cut. The guide clip made the framing tight.
- **SH020** 5 / 152 / T04. Leonard's start frame (shade, walls), an operator drifting in the
  passenger seat, car motion shown on the actor. Before: no in-car feel, and "pops" was spoken.
- **SH030** 1 / 21 / T01. No guide, one simple action ("finally a shot you got right").
- **SH040** 2 / 30 / T02. Start and end stills, lamp on and lamp off.
- **SH050** 7 / 420 / T05 (720p, 14 s). Leonard's start frame and "Count of cigarettes: one".
  An extra's face was fixed with a free region comp.

### S04 Side street, the big man
- **SH010** 2 / 47 / T01 + T02 (forward extension). Text and elements, no previz.
- **SH030** 1 / 12 / T01 (loved). One location element; about 2 s used.
- **SH040** 3 / 75 / T03. Rewritten to describe T01's lucky look; fear made physical.
- **SH050** 2 paid / 24 / T02 (backward extension of a flipped T01). The flip was free.
- **SH060** 7 / 188 / T07. "Plain, natural fast walk", eyes on his phone, the guide edited.
  Before: mechanics read "funky", and "like a wall" gave a statue.
- **SH070** 7 / 167 / T07. "Well under one second, real-time, news footage, no slow motion".
  Before: a slow-motion fall.
- **SH080** 9 / 270 / T07 + T09 (loved). "Underplayed, hidden camera, head almost still".
  Before: smiles, and `video_edit` did nothing.
- **SH090** 4 / 73 / T02 (loved) + T03 (extension). The last frame of SH070 as the pose
  reference; the fox tactic.
- **SH100** 3 / 119 / T03. The approved prompt with the new actor (recast).
- **SH110** 7 / 205 / T07 (loved). The over-the-shoulder wording. Before: profile two-shots.
- **SH120** 10 / 204 / T10 (loved). "Grimace" instead of "grin", held close from frame 1.
- **SH130** 6 / 75 / T03 (`video_edit` added the crowd and phones, loved).
- **SH135** 11 / 168 / T10 + T11 (backward extension). The approved prompt word for word with
  the actor swapped. Before: the SH120 frame carried the old actor in.
- **SH140** 6 / 72 / T05. Same seed; gentle verbs replaced "pry, yank, wrestle".
- **SH020** 1 / 12 / not in cut.

### S05 The run, the bonds
- **SH010** 3 paid / 51 / T02 + T03 (backward extension: "a bit paranoid, fixing his tie").
- **SH020** 8 / 137 / T10. The absolute angle first, the dolly as a physical rig, words only,
  "not graded orange". Before: GPT stills, the guide's boxes, a vanishing-point angle.
- **SH030** 3 / 65 / T03. Same seed, "that same briefcase", the accent stated.
- **SH070** 5 / 156 / T02. Leonard's notes applied. Three 720p takes after it never beat it.
- **SH080** 7 paid / 277 / T06 + T07. A guide with the pebble drawn at true size, a narrow lane,
  a backward extension. The pebble is planned as a composite.
- **SH090** 7 paid / 84 / T07. Half-length prompt, no money words, the sheet sized against the
  body.
- **SH110** 13 / 162 / T13 (notes say T12). A very low angle, about 25 scattered sheets,
  restrained light. Before: "a poorly made commercial", biblical shepherds, a modern European
  city.
- **SH115** 6 / 161 / T06. The bond's real size against the body, the woman ordinary, no gasp.
- **SH120** 1 / 12 / T01. Elements only.
- **SH130** 7 / 116 / T07. About 12 people, an empty street behind.
- **SH140** 6 / 208 / T04 + T06. No guide, a wall behind him, a timed reach, the gun element.
  Before: "no human acts like this".
- **SH145** 6 / 266 (all 720p) / T06. Rewritten as a lived-in 1970s block, "the camera does not
  move on purpose", each neighbor on their own.

### S06 The shooting
- **SH010** 4 / 72 / T04. The guide dropped; a documentary riot crowd, arms close to the body.
- **SH020** 5 / 180 / T05. "Fires out of pure terror, hates that he did it". Before: "a bad
  videogame".
- **SH025** 2 / 24 / T02. Leonard's own frame for place and point of view.
- **SH026** 4 / 48 / T04. "Real-time 24 fps, a tiny brass glint gone in a frame".
- **SH030, SH040, SH050** 14 / 246 / not in cut. SH030 T04 (an extension of SH020 T05) was "ok
  perfect" and was meant to cover SH040 to SH060. The record gives no reason it is off the
  timeline.
- **SH060** 2 / 24 / T02. A still of an approved take for look only; explicit lens and distance.

### S07 The pipe
- **SH010** 2 / 30 / T02. A new start frame with him alone.
- **SH020** 1 / 12 / T01.
- **SH030** 2 / 36 / T02. The pullers written in, the guide dropped, a wall frame.
- **SH040** 5 / 69 / T04 + T05 (extensions of T02). The attackers kept out of frame to hide an
  inverted world.
- **SH050** 6 / 90 / T05. The face element dropped, 10 named diverse extras, "flat and sideways,
  never overhead".
- **SH060** 8 / 84 / not in cut ("very nice" on T06; the reason is not recorded).
- **SH070** 8 / 108 / T08. A wall 3 m behind him instead of "no sky"; "a short, sharp burst".
- **SH080** 3 / 45 / T03. A start frame from the previz layout, a denser crowd running in
  different directions.

### S08 The helicopter, the sniper
- **SH010** 8 / 96 / T01 + T03 + T08. The start frame locked the animatic composition (T03,
  loved).
- **SH020** 3 / 52 / T03 (720p forward extension).
- **SH030** 5 / 60 / T03 + a post kick. The scope point of view, people tiny.
- **SH040** 8 / 168 / not in cut. Mortar-like hits, copied references, prompts growing to 1,782
  words. "I give up."
- **SH050** 2 / 27 / T02. The last frame of SH020 T02 as the start frame.
- **SH060** 5 / 78 / T05. "Natural and restrained, never exaggerated", fewer beats.
- **SH070** 5 / 60 / T05 (backward extension of T04). "VERTICAL, like a plumb line".
- **SH080** 1 / 12 / T01.

### S09 The square, aftermath
- **SH010** 3 / 162 / T03. Elements by id, no guide. 17 filter blocks, refunded.
- **SH020** 3 / 117 / T03. **SH030** 1 / 12 / T01. **SH045** 1 / 21 / T01 ("perfect", one
  crane move).
- **SH040** 4 / 48 / not in cut. A toy render, the wrong place.
- **SH050** 7 / 126 / T07. The location plate of an approved scene; frames repaired.
- **SH060 / SH080** 2 / 48 / one 8 s take split into two shots.
- **SH070** 5 / 48 / T07. An end_image with real text.
- **SH090** 3 / 54 / T03. She stands between him and the camera.
- **SH100 / SH120** 2 / 78 / T02 split. The helicopter "directly behind her".
- **SH110** 4 / 48 / T04. The only reference was an approved SH050 frame. Before: an "AI
  composition".

### S10 The end
- **SH010** 7 / 342 / T04 + T09 (12 s forward extension). "Start with the sky only", the dog
  "smaller than the sun disc".

---

## Part 6. Leonard's taste in his own words (ROUTINE)

On realism:
- "a poorly made commercial, not a grounded realist war film... I need realism"
- "natural and unplanned, like a documentary... never an intentional slow zoom"
- "not epic: raw, violent, realistic"
- "less symmetrical, less staged, more natural"
- "looks like previz, not live action"
- "more like 35mm film"; "light too orange"

On acting:
- "no human acts like this"
- "still looks like acting"
- "the gasp is ridiculous... be realistic, not theatrical"
- "less happy and more mortified, more human"
- "more in the eyes"

On crowds:
- "they all act the same"
- "all run in different directions"
- "the crowd... needs to be mixed"

On scale:
- "tiny in the distance, not a giant dog"
- "the crowbar is gigantic"

On method:
- "take the original prompt and change only the new character"
- "Make the location first"
- "Use a real reference, be specific"

---

Certainty in this document: the FACT lines are traced to notes, ratings or the 2026-11-24
timeline. The INFERENCE and WW2 lines are untested.
