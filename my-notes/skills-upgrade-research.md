# Skills + references to upgrade the Town Story Engine (researched 2026-12-11)

The engine's Blender is 5.3 (`production/blender-portable-backup`), so skills that need "Blender 5.2+" fit.

## Recommended installs (all MIT, checked on GitHub; nothing installed yet)
| repo | stars | last push | what it gives us |
|---|---|---|---|
| EL4CTEO/blender-skills (28 skills, CI-tested, 1.7-2.5K installs each) | 5.6K | 2026-12-07 | `blender-stylized-npr` (toon bands, rim, outlines, Line Art), `blender-lighting-lookdev`, `blender-time-of-day`, `blender-pbr-materials`, `blender-texturing`, `blender-geometry-nodes`, `blender-environment-kits`, `blender-hardsurface-modeling`, `blender-character-rigging`, `blender-facial-shapekeys`, `blender-animation` (loop checks, root motion), `blender-clothing` (no clipping), `blender-hair-grooming`, `blender-simulation`, `blender-weather-fx`, `blender-asset-qa`, `blender-export-pipelines` (Roblox) |
| arjun988/blender-skills (~190 skills) | 6.6K | 2026-12-10 | `cartoon-style`, `chibi-style`, `character-artist`, `prop-artist`, `environment-artist`, `lookdev`, `lighting`, `camera-cinematography`, `collision-proxy`, `cloth-sim`, `vfx-fx`, `qa-review`; huge, install only the picks |
| roble3/cc-blender-skill | 238 | 2026-10-12 | `blender-animation` (4K installs), `blender-cameras`, `blender-rendering` |
| scenario-labs/skills | 5.0K | 2026-12-08 | already installed locally: `scenario-blender-*` |

## Already installed here (relevant)
blender-animation, blender-cameras, blender-lighting, blender-materials, blender-modeling, blender-rendering, blender-pro-workflow, cloth-sim, compositing, color-grading-finishing, lowpoly-style, scenario-blender-{animation,lighting-rendering,rigging,texturing-shading,previs-storyboard}, particle-system, make-town-video.

## Web references found
- Roblox DevForum "Making soft and good GFX lighting" (emissive planes, soft look); EEVEE is the usual choice for cartoony soft renders.
- Roblox docs: metalness/roughness PBR, 4 bones per vertex, facial animation by joints (FACS), no blend shapes.
- Toon in EEVEE: github.com/TehMerow/Tutorials (Toon Shading with Eevee, Line Art with Blender), BlenderNation toon outline tutorial, 80.lv anime toon shader with Blender 5.3 lighting nodes, Blender Studio "Toon Character Workflow".
- Community rig mentioned by Roblox artists: "Ultimate Roblox Rig" by Matt RBX (not verified).

## Engine gaps to attack with them (from what we saw in the Third Button frames)
1. Look: flat colours, no outlines, plain white blob ceiling lights, huge empty ceilings -> toon/NPR + lookdev + lighting skills.
2. Surfaces: single-colour blocks -> PBR materials, subtle texture/wear, bevels (weighted normals).
3. Characters: stiff sit pose (shins splayed under tables), static faces -> rigging, facial, animation (secondary motion, easing, holds).
4. Clipping: now linted by CLIP; clothing/collision skills add proxies.
5. Environment/objects: bare sets and simple props -> environment kits, geometry nodes, prop artist, asset QA.
6. Camera: wide shots with tiny actors -> camera-cinematography (lens, DOF, framing rules).
7. Post: grade/bloom already on GPU; add compositing (glare, vignette, grain) and weather/FX.

## One-scene look test (2026-12-11)
`bounce/render/polish.py` (opt-in; `blender_render.py --polish none|soft|soft_outline|toon`, default none; `none` verified identical to the old path up to render noise, max 1 level).
- soft: surface noise variation on set mats, calmer lamps, key (shadowed) + fill/rim (no shadow), trim + chair rail + table skirt for the dining sets, neutral ceiling.
- soft_outline: + inverted-hull outline on actors and props (explicit reversed shell mesh, NOT Solidify: Solidify keeps the original surface and renders a solid fill). Copies live in their own collection and follow the original's visibility. Held items are only outlined if named actor_/prop_.
- toon: + 3 cel bands (Shader to RGB) on actor and prop materials. Flattens the green-hour tint on faces.
- Cost per 1080x1920 frame at 8 samples: none 0.45 s, soft_outline 0.69 s (three shadowed area lights cost 1.5 s, so only the key casts now). About +4-5 min on a 60 s story at 3 jobs.
- Sheet: my-notes/look_test/look_test_sheet.png. Not yet done: per-set light rig (lights are placed from frame 0 actor positions, so they can jump between cuts), story_render does not pass --polish through yet, chandelier is a flat disc.
