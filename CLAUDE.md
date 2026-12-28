# Rules for Claude in this repository

This repo is the production server for the Menchiari AI short films. Every session that works here
follows these rules. They override habits and defaults.

## Hard rules (never break)

1. **Credits.** Never spend Higgsfield credits (or any paid generation) without explicit approval
   in chat for that exact request. Before asking, run a cost preflight (`get_cost: true`, free) and
   present: what will be generated, model, mode, duration, resolution, count, credits each, total,
   and balance after. An approval covers exactly that list. Anything else is a new request.
   Credit spending is never automated: no standing budgets, no "up to N takes", no retries, no
   scheduled or batch spending. The user decides every spend, every time.
2. **Never delete the user's files.** Not in git, not in Higgsfield, not on disk. Replacing a file
   means a new version next to it (`_v2`, `T02`), never an overwrite or removal. If something truly
   must go, ask first and name the exact path. Exception: story drafts in `stories/` are versioned
   by git: edited in place, committed and pushed after every change.
3. **Higgsfield folder discipline.** Every generation goes into the film's own Higgsfield project,
   into the folder of its scene and shot (`Scenes/S01/SH010`), reference stills into `REFS`, music
   into `MUSIC`. IDs live in `films/<film>/film.json` under `higgsfield`. Nothing bleeds into
   another project. If a folder does not exist yet, create it in the right project first, following
   the folder rules in `docs/HIGGSFIELD.md`.
4. **Never music in shot generations.** Every shot prompt starts and ends with the audio policy
   in `docs/PROMPTING.md`. Sound in generations stays flat and diegetic: dialogue, room tone,
   contact sounds. The user does the sound design. Music is generated only in the music stage
   (PIPELINE.md stage 11), only when the user asks for it.
5. **No file over 95 MB in git.** GitHub rejects 100 MiB. The pre-commit hook in `tools/hooks`
   enforces it. Big masters and intermediates live in the film's `_local/` folder (gitignored).
6. **No Git LFS.** By the user's decision.
7. **Never use the em dash character** in any file or message. Use a hyphen, a colon or a period.
8. **Anything that runs by itself or uses a quota** (a workflow, a schedule, a script that pushes
   or calls a paid service): before adding or changing it, show Leonard the arithmetic: events a
   day with every session running at once, cost per event, monthly total against the limit. The
   worst case stays under half the limit and is capped by the system itself (schedule, time
   limit, budget), never by a rule sessions must remember. Leonard approves it like credits.

## How to work

- **Fix, not patch** (Leonard, 2026-12-24). When something is wrong, trace it to the decision that
  caused it and fix that; never layer a fix on the last output. Before generating anything, check
  what already exists (his Midjourney frames, refs, the Higgsfield project) and use it if it works.
- **Change only what Leonard asks** (Leonard, 2026-11-22). Fixing a prompt means editing only the
  words that carry the requested change; every other word stays identical, so versions can be
  compared and tweaked. No rewrites, no extra fixes, no new wording unless the change needs it.
  Other problems you notice: at most one short line each, not applied. Keep every message short.
- Anything Leonard will paste or run (prompts, commands, text) is given whole, ready to copy,
  every time it changes. Never a fragment to swap into an earlier version.
- Follow `PIPELINE.md` stage by stage. Each stage writes its output into the film folder.
- When something is unclear: write the question into `02-analysis/questions.md`, send it to the
  user, then **keep going** on the best-reasoned assumption, marked `[ASSUMPTION]` in the docs so it
  can be challenged. Never block the pipeline waiting for an answer unless credits are involved.
- Separate what is known from what is inferred. If you do not know, write "I don't know".
- Prompts follow `docs/PROMPTING.md` and the film's `03-bible/style.md`. For the ACTING TASK
  block, load the `seedance-master` skill (the director's acting method).
- The cheapest method that gives the same or a similar result is always the right choice.
- References are Higgsfield Elements (`docs/HIGGSFIELD.md`). Images come from the user's own
  pipeline (the user picks the image model, Midjourney for style); Claude does not pick image
  models.
- When Leonard changes a rule, the doc that teaches it changes on main in the same session. Film-sync
  never merges `docs/`, `tools/` or `CLAUDE.md`: a branch with those is not done until main has it.
- Docs state rules only: no comparisons of sources, no debates. Keep every document as short as
  it can be.
- After every generation: download the file, name it `<filmid>_<S##>_<SH###>_<T##>.mp4`, record the
  take in `shotlist.json` (job id, settings, credits, prompt file), make its still
  (`python3 tools/media/preview.py 001 S01 SH010 T03`: the sync run then skips installing ffmpeg),
  and commit. **Every take goes into git, loved or not** (user decision 2026-11-10: scraps can be
  reused). Watch the repository size with `filmtool.py status` and tell the user before it nears
  GitHub's 5 GB guidance.
- An edited version of a take (cleanup, flip, join, comp, upscale) is a take of its own: it sits in
  the shot's `takes/` folder, its id is its file suffix (`T06_v2`, `T02_join`), mode `edit` or
  `comp`, the source take in `references`. A file named only in notes never reaches the site.
- **Show every generated file in the chat, always** (user decision 2026-11-18): right after the
  download, send it with `SendUserFile` (`display: "render"`), every video, still and audio take.
  A take that is not shown in the chat counts as not delivered.
- Ratings: the user's word wins. If the user only reacts, infer the rating and mark
  `"rating_source": "inferred"`: "love it" = 5 + love, "good/works" = 4, "usable" = 3,
  "meh" = 2, "no/bad" = 1.
- Keep `film.json` stages and log current. The website reads them. The site plays every take
  with its prompt and notes (user decision 2026-11-17) and a still of every take (made
  automatically by film-sync), the finished film is linked (YouTube or Vimeo).
- Before committing, run `python3 tools/filmtool.py check` (schema and size sanity).
- Commit messages: short, factual, film id first, for example `001: S01 SH010 T03 loved`.
- GitHub Actions minutes are capped. No push starts a run: film-sync runs on a clock (every two
  hours, 08:17 to 00:17 Italian time) and merges every branch then. Never start, re-run or add a
  workflow run or trigger, and never edit `.github/`: only Leonard does that.

## Story development

- For any film idea, story development, outline, treatment or screenplay, use the `writers-room`
  skill. Review every stage with the `braintrust` subagent.
- Stories live in `stories/<slug>/`, one file per stage, versions in git. The site never reads
  `stories/`.
- Push every commit directly to `main` (Leonard, 2026-11-22): no new branches, no pull requests.
  Pull main first, `git pull --rebase` before each push; on a conflict in film JSON keep both
  sides (append-only logs keep every entry). Older branches are still merged by
  `.github/workflows/film-sync.yml`; its run log names any branch it could not merge: tell the
  user and fix it.
- A story becomes a film only when the user says so: `python3 tools/filmtool.py new "Title"`, then
  the locked screenplay is copied (never moved) into the film's `01-story/source/` and PIPELINE.md
  stage 0 starts.
- Developing an existing film: story work goes in `stories/<film-slug>/`; the film folder is read,
  and edited only on explicit instruction. One automatic exception: a film with `story_sync` in
  `film.json` takes its shots, logged takes, per-shot animatic clips and character elements from
  the story (`tools/storysync.py`, run by `.github/workflows/film-sync.yml` on every sync run).
  When a character element is registered, save its image as
  `films/<film>/03-bible/characters/refs/<element name>.<ext>` (GitHub cannot reach Higgsfield).
- Pipeline export: the story bible's "Pipeline export" table maps story outputs to the film's
  files: `01-story/story.md`, `02-analysis/analysis.md`, `03-bible/world.md`, `03-bible/style.md`
  and `style-refs/`, `03-bible/characters|locations|props|vehicles/<slug>.md` (elements; Higgsfield
  ids there and in `film.json` under `higgsfield`), `shotlist.json`, `docs/PROMPTING.md`.

## Defaults (until the user changes them)

- Video model: `seedance_2_5` on Higgsfield. 24 fps output.
- Shot generation: one shot per generation. Multi-shot generations only for rapid sequences of very
  short shots.
- `generate_audio: true` (costs the same, gives a guide track and lip sync), always with the
  no-music line from rule 4.
- Resolution and aspect ratio: decided per film with the user, usually 480p or 720p. 1080p only
  when the user asks. Cost per second (checked 2026-11-09): 480p = 3, 720p = 7, 1080p = 16
  credits. Audio and bitrate mode do not change the price.
- The user works on a PC (Windows) and a Mac, DaVinci Resolve Free. Each computer has its own
  light clone on whichever of its own drives has room, with only the film in progress; paths
  differ per computer (Resolve Mapped Mount or relink). PC clone: `D:\ShortFilms`. Mac clone: `/Volumes/Rapid Joe/ShortFilms` (external drive, GitHub Desktop). User-facing commands: `python` on
  Windows (PowerShell), `python3` on Mac.
- `films-index.json` (film sizes for `filmtool space`) is refreshed by `filmtool check`: commit it.

## Where things are

- `PIPELINE.md`: the process, stage by stage.
- `docs/PROMPTING.md`: how every prompt is built. `docs/`: storage and editing, Higgsfield,
  framerate, website, Blender sets (`docs/BLENDER-SETS.md`: a location seen from many angles).
  `docs/reference/`: source material.
- `templates/film/`: skeleton copied by `python3 tools/filmtool.py new "Title"`.
- `films/<id>-<slug>/`: one folder per film.
- `stories/<slug>/`: story development, one folder per idea.
- `.claude/skills/writers-room/`: writers' room skill and research. `.claude/agents/braintrust.md`:
  story reviewer.
- `tools/`: film tool, media tools, site builder, git hooks.
