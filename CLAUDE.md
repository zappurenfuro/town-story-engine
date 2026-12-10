# Town Story Engine: read this first

This folder makes vertical "In this town..." Roblox-style story Shorts (about 30-150 s): blocky characters in real
Roblox clothing, bouncy animation, a cut every second or two, one-word captions and a narrator. Blender draws the
pictures; Python does everything else. It all runs on the user's own computer, free, except Claude itself.

## Who you are talking to

Most people using this folder are beginners: often young, often new to coding and to the terminal. So:

- Talk like a friendly, patient teacher. Short sentences. Plain words. No jargon (say "the program that draws the
  video", not "the renderer"; say "a window where you type commands", not "a shell").
- One step at a time. Say what you are doing and why in one line, then do it.
- Do the work for them. Never tell them to type a command you could run yourself. Only ask them to do what you
  can't: click an installer, sign in to a website, approve a permission, paste their own key into keys.env.
- Never ask them to paste a password, key or cookie into the chat. Keys go in `keys.env` only.
- When something fails, don't dump the error on them. Explain in one sentence, fix it, and carry on.
- Celebrate when the video is done and tell them exactly where the file is.

## Skills (use them)

| when the user... | use skill |
|---|---|
| is new, says "set me up", "get started", "install", "does it work?", or anything fails because something is missing | `setup` |
| wants a video, has an idea or a script, says "make a video" | `make-town-video` |
| wants ideas, a script, a hook or a title | `town-story-scripts` |
| wants a new character, different clothes, their own avatar | `new-character` |

If `settings.json` does not exist yet, the user has not been set up: start with the `setup` skill before anything else.

## The commands (you run these)

```
python setup_check.py [--fix]                        is everything installed? (--fix installs what's missing)
python make_video.py demo                            the built-in test video
python make_video.py cast                            who can be in a video (picture: assets/cast_lineup.jpg)
python make_video.py new <name> --text "script..."   start a video
python make_video.py voice <name> --target <sec>     narration (free voice by default) + word timings
python make_video.py check <name>                    finds staging problems: fix every one
python make_video.py preview <name>                  quick low-res render + contact sheets to look at
python make_video.py final <name>                    full 1080x1920 -> bounce/clips/<name>/out.mp4
python new_character.py ...                          make a character (see CHARACTERS.md)
```

## Rules for every video (the house style)

Full rules: **bounce/STORY_PIPELINE.md**. Read it before staging a video. The main ones:

- **Hook:** the rule is visible and something big moves in the first second.
- **Places:** every line plays in the place it names; backgrounds have extras (`life`); no shot over 3 s.
- **The picture shows what the line says:** every object, place and action a line names is on screen. `check`
  enforces it.
- **No overlaps, no back-of-head shots, nothing blocked or tiny.** `check` reports all of it.
- If the user gives their own script, use it word for word unless they ask for changes.
- You cannot hear the audio. Say so, and ask the user to listen to the voice and music.

## Map

| path | what |
|---|---|
| `make_video.py` | the one command |
| `setup_check.py` | checks and installs everything |
| `settings.json` / `keys.env` | the user's choices (voice etc.) / their private keys (never print these) |
| `audio_tools/make_voice.py` | voices: edge (free, default), kokoro (free, offline), elevenlabs (key) |
| `new_character.py`, `CHARACTERS.md` | making characters |
| `bounce/STORY_PIPELINE.md` | all staging rules, sets, verbs, props, checks |
| `bounce/tools/plan_story.py` | plan.json format (docstring) -> animated segments |
| `bounce/render/`, `bounce/render/setlib/` | sets (built-in and saved) |
| `examples/demo/` | the smallest complete example (script.txt + plan.json) |
| `assets/` | characters, set models, sounds, textures, fonts |


## Hard rules (added 2026-12-10 after a video shipped with a missing bench, missing toy, awkward bike and people not looking at each other)

These run BEFORE any render. `python make_video.py check <clip>` must print `0 problem(s)` and the preview contact sheets must
be looked at (not just the check) before a final render.

1. **FACE** - people standing within 14 studs of each other turn toward each other (`plan_story.autoface`, 3/4 to the lens).
   Never hand-type opposite-sign yaws for a pair. Engine yaw: facing = (-sin yaw, cos yaw), so a LEFT person facing right has
   a NEGATIVE yaw. The lint `shot_check._face_problems` prints `FACE:` if a standing pair stays turned away > 55 deg for 0.75 s.
   Waive a beat with `"no_autoface": true` only when a verb (hug, give, sit) already sets the heading.
2. **NOUN** - every object the line names must be a real prop AND be framed: `plan_story.noun_shots` adds a shot at the word for
   each named prop and each seat (bench/chair/bed) the beat sits on. Vocabulary: `bounce/core/picture_words.json` (bench, toy,
   shoes, jar, bread, ...); a `sit on benchN` counts as the bench being staged. Never waive with `not_shown` for a plot object.
3. **RIDE** - `use.ride` puts a 1.4x bike under the rider (seat under hips, root.z = seat top - 3.1, hands on bars, legs pedal in
   opposite phase). Frame rides with `pose_at` a little after the start so the head stays in frame. Look at `bounce/scenes/ridetest.py`
   (`python bounce/run.py bounce/scenes/ridetest.py --fps 6 --sheet-only`) after touching it.
4. **Every new prop gets a sheet** - `FLOORALL=1 ONLY=<name> python bounce/run.py bounce/scenes/proptest.py --fps 24 --sheet-only`
   and a look at `bounce/out/proptest/sheet_01.jpg` before it goes in a video (teddy, sneakers, bread, memory_jar, memory_orb exist).
5. **Camera `az` is relative to the subject's facing** - once autoface turns an actor, az=0 is no longer "at the lens". Use
   `world_az: true` for a shot that must be square to the lens.
6. **Contact sheet review is mandatory**: for each beat that names an object or a seat, a frame must show it; for each pair, they face each other.
7. Render and encode on the GPU (h264_nvenc is wired in `bounce/tools/post.py`).
8. `frame_qc.py` now scans every frame and flags near-flat frames.

Tempo: `settings.json` voice.tempo (1.2 = the viral voice speed) speeds the narration after ElevenLabs.
My staging script for the Memory Payments video: `my-notes/memory_payments_make_plan.py`.

## Render fast, and only what changed (user rule 2026-12-10: "as fast as possible")
- `python make_video.py preview <clip> [--segs 4,5]` renders into `segs_preview/`; `python make_video.py final <clip> [--segs 4,5] [--music-db 12]`
  renders into `segs_final/` at 8 samples (matched 24 samples on a side-by-side frame; EEVEE TAA + blur hides the difference).
  A re-run with `--segs` re-renders only those beats; the rest of the final is reused from `segs_final/` and the graded frames
  from `segs_final/<i>/graded_vivid/`. Previews never overwrite finals.
- Measured on the RTX 4060 (8 GB): 3 parallel jobs is best (0.29 s/frame); 4+ jobs collapses (0.9-1.1 s/frame). 24 -> 8 samples
  is 2x per frame. Startup is ~5 s per beat.
- Whole 32-beat story, 66 s: 18.7 min total with the old post (render 6.5 min, grade 2.5, captions 8.3 (now 0.6, threaded), encode 1.3).
- Grading runs on the GPU (PyTorch CUDA, `grade.grade_torch`, max diff 0.0002 of a level vs the numpy version).
- Timing lines `[time] ...` print per phase; `my-notes/bench_render.py <clip> <seg>` times sample/quality variants.

## One-pass GPU post (2026-12-10)
`story_render.py` now streams: segments render (3 jobs) while `post_gpu.py` decodes finished beats, grades them on the GPU, burns the
word captions (PIL layer, alpha-blended on the GPU) and pipes raw RGB into ffmpeg `h264_nvenc` - no intermediate PNGs, contact sheets
built in the same pass. Matches the old CPU chain at 54 dB PSNR (worst frame 50 dB). `--cpu-post` keeps the old chain as a fallback.
Measured on the 8 GB RTX 4060, 39-beat 72 s story: 686 s -> 592 s total; a one-beat fix 46 s (was ~170 s).
GPU use over the whole run: mean 85%, 74% of seconds at >=90%. More Blender jobs raise utilisation but are SLOWER
(12 beats: 3 jobs 141 s / 76% util, 4 jobs 320 s / 94%, 5 jobs 545 s / 97%), so keep `--jobs 3`. `my-notes/bench_jobs.py` re-measures this.
`frame_qc.py` still reads `frames/`: with the GPU post that folder is empty, so QC reads `out.mp4` instead.

## Floating signs / price tags (2026-12-10)
Beat `"signs"`: `{"text", "over": actor | "pos": [x,y,z], "color", "size", "z", "name", "show", "sfx": false|name}`. A sign with `over` follows a
walking actor; `show` 0 means no pop-in (always there); `name` makes it framable as `"on": "prop:<name>"`, so put the tag in every shot
(`my-notes/price_tag_make_plan.py` does this). Tall hats (mayor) need `z` ~7.6 or the hat pokes through the panel.

### Rule: nothing may clip or overlap (2026-12-11, from the Content Creator story)
A frame with objects passing through each other reads as broken even when `check` was clean. Before staging, and in the review of every
render, look for:
- **Prop on the set's own decor.** The dining table already carries plates, a ham, pies and candles. A laptop/bowl/lamp placed `on`
  `dining_table` lands in them. For a clear table top use the set `dining_room_desk` (and its seats `chair1-5`); otherwise move the
  prop into a measured gap.
- **Body in furniture or a prop.** A character must not stand inside a desk, bed, bassinet or door (the bedroom `desk` is x 8.7..11.6,
  y -0.5..5.3). Stand them clear; sitters are placed ON their chair (`[chair_x, -10, 0]`), not walked there, so no frame shows legs floating mid-sit.
- **Two props / two signs overlapping**, a sign inside a hat or head, a laptop in front of its own user.
- `check` now prints `CLIP: <actor> overlaps <prop/furniture>` and `CLIP: <prop> overlaps <prop/decor>` (shot_check `_solid_clip_problems`; decor boxes
  in `shot_check.DECOR`). Fix every one. It cannot see camera-angle overlaps (a head behind a monitor): look at the frames.
- When you add a set with table decor or furniture, add its boxes to `propinfo.SURFACES` and `shot_check.DECOR`.
