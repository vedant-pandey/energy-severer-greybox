# Energy Severer — Codex CLI handover

Handover date: 2026-12-28. This document records the user-approved direction and the current implementation, not a new approval to publish changes. Read [AGENTS.md](AGENTS.md) before editing.

## Objective

Produce an original, anime-inspired five-minute cinematic fight featuring the user's eventual anime avatar and a towering armoured challenger, with the hero's exceptional blade blocking attacks and severing energy. The user described a classic tournament platform in a grassland and wanted a progression from sunset to moonlight. Use original/properly authorized assets. The current opponent and hero are temporary original stand-ins; do not quietly substitute a final likeness or upload personal photographs to this public repository.

**Hard requirements:** 300 seconds, 24 fps, 7,200 unique frames, one uninterrupted perspective camera with no cuts; camera may orbit, track, crane or move around the fighters. Four chapters are production divisions, not edits. Preserve all approved story beats, character scale and lighting progression unless the owner explicitly requests changes.

| Chapter | Time (exclusive end) | JS frames (inclusive) | Blender frames (inclusive) | Count |
|---|---|---|---|---|
| The Arrival | 00:00–01:00 | 0–1439 | 1–1440 | 1440 |
| The Unbreakable Blade | 01:00–02:24 | 1440–3455 | 1441–3456 | 2016 |
| Breaking the Limits | 02:24–03:48 | 3456–5471 | 3457–5472 | 2016 |
| The Final Severance | 03:48–05:00 | 5472–7199 | 5473–7200 | 1728 |

Hero 1.75 m, opponent 2.13 m, sword nominally 1.25 m, platform 30×30 m and 0.5 m high, 1 m reference stone. The dimensions other than fighter heights are design choices. Output target 1920×1080 at 24 fps, with original audio only if later requested. The four segment boundary times are exactly 0, 60, 144 and 228 seconds.

## Repository state

- Public repository: https://github.com/vedant-pandey/energy-severer-greybox
- Approved branch `main` at `0a98904b3525dd9754b8ca8d0d3e2049a0a0c46d`: browser greybox + phase 2 Blender animatic. User confirmed local build and verify using Blender 4.5.3 LTS on macOS.
- Review branch `phase3/anime-lookdev` implementation commit `4783c7a5bd1e3a9c054a84d3ade350a5c3483626` (this handover may add a subsequent documentation commit). Draft PR #1: https://github.com/vedant-pandey/energy-severer-greybox/pull/1. **Not approved or merged.** Start here after inspecting status and current remote changes; do not replace main, force-push, or discard local edits.
- The cloud agent implemented and verified phase 3 on Blender 4.3.2; the owner's Mac has Blender 4.5.3 LTS. No phase 3 Mac validation has been reported yet.
- Phase 3 generated 405 scene objects, verified 7,200 frames at 24 fps, one camera, chapter markers and sampled camera clearance. Browser timeline and canvas smoke tests passed. Rendered and inspected frames 1760 (daylight), 4321 (beam), 6400 (moonlight); the images below are actual renders. The full film has not been rendered.
- Current visual quality is stylized geometric/cartoon look-development, not final anime character art or hand-drawn animation. Rigid articulated mesh segments, schematic gait/strikes and keyed projectile/arena effects are known limitations. Hair, clothing, grass and rubble lack complete physically simulated secondary motion. Facial acting, exact contact, smooth skin deformation and a final user likeness are unfinished.

## Source map

| Location | Role |
|---|---|
| `scene.js` | Source of truth: deterministic timeline, camera spline, fighter roots, energy events, day-night progression, damage and defeat. JS coordinate order x,y(up),z. |
| `index.html`, `viewer.js` | Dependency-free browser greybox, playback and camera map. Keep functional. |
| `test.js`, `viewer.test.js` | Exact frame count, camera bounds/clearance/continuity and mock DOM/canvas checks. |
| `blender/export_timeline.js` | Samples JS scenes into JSON, default step 6 frames and exact final sample. |
| `blender/build.py` | Reproducible Blender generator; x,-z,y coordinate conversion; rigs currently individual linked parts; lighting, effect meshes, camera, animation, renders. |
| `blender/anime_shapes.py` | Procedural loft, tapered limb, curved hair lock and fabric panel primitives. |
| `blender/verify.py` | Blender frame range, fps, single camera, chapter markers, sampled lens and clearance. |
| `blender/review.py` | Local PNG preview renderer + review.json index. |
| `blender/README.md` | Build, current limitations, and review commands. |
| `blender/previews/phase3/` | Actual review renders: frame-1760.jpg, frame-4321.jpg, frame-6400.jpg. |

## First local session (macOS)

Use the existing local checkout (normally under the owner's personal project directory). Check for uncommitted changes first. Do not use a destructive reset.

```bash
git status --short --branch
git log -5 --oneline
git fetch origin
git switch phase3/anime-lookdev
git pull --ff-only origin phase3/anime-lookdev
node test.js && node viewer.test.js
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
"$BLENDER" -b -P blender/build.py -- --output blender/energy-severer.blend
"$BLENDER" -b blender/energy-severer.blend -P blender/verify.py
"$BLENDER" -b blender/energy-severer.blend -P blender/review.py -- --output renders/review --frames 1760,4321,6400 --percent 45 --samples 40
```

If the branch has diverged or manual scene edits exist, stop and discuss before overwriting anything. Prefer a separate named output or worktree. Blender's file and render folders are ignored; source scripts are canonical. Inspect actual PNGs; no claim of a visual pass from logs alone. For interactive review, open the generated .blend and use camera view. The review script can render additional exact frame lists. No dependency installs or network changes without user approval. Do not include a reference image in a public Git commit.

## Next production milestone — rig and choreography

1. Verify phase 3 on Blender 4.5.3, render review frames and show owner the existing result. Ask for feedback. Use a provisional original long-haired, bearded swordsman until reference photos arrive; user explicitly selected this temporary approach. Do not block reversible rig tests on missing photos.
2. Before committing to a character design, create an original consistent concept/turnaround (front, side, back, face close-up, silhouette, outfit and blade). Obtain approval; if the owner wants likeness, request photos privately and keep outside the public repo.
3. Move beyond rigid segmented look-dev: introduce reusable skeletal armature, deformable topology/weights, articulated hands, planted feet with IK, torso/head counter-rotation, facial controls, and reusable materials. Prefer modular asset loading and separate scene/rig code. Build and evaluate a short representative test, e.g. the 64–79 second parry sequence, before applying to all 5 minutes. Use original or appropriately licensed models/assets only.
4. Improve action with readable anticipation, contact, follow-through, grounded movement, blade target alignment, hit-stop if it does not alter duration, visible split-energy trajectories, and smooth camera framing. Check character collision, foot sliding, sword contact, camera clipping, horizon and silhouettes. Keep underlying timeline and hard timing unless user approves a change.
5. Build lighting/VFX passes (stylized light bands, ink lines if desired, particles/sparks, grass wind, debris simulation, sunset and moon visibility). Render selected shots at increased quality, measure seconds/frame and estimate 7200-frame render cost before full render. Use resumable image sequence rather than direct long MP4 render.
6. After owner approval, render full frame sequence and assemble 24 fps video, validate exact duration and frame count. Sound is optional and separate; use original or authorized audio. No full video/audio has been produced yet.

### Suggested first task to give Codex

"Read HANDOVER.md and AGENTS.md. Inspect Git status and phase3/anime-lookdev; avoid touching main or overwriting a manually edited scene. Run local tests, build with Blender 4.5.3, and render the three review frames. Report actual outputs, issues, and proposed rig/choreography improvement for a single short test sequence. Stop for my approval before changing the approved timeline, installing software, pushing/merging, or rendering the entire film. Keep reference photos private."

## Review and permission gates

Start with a workspace-write sandbox and on-request/manual approvals. The agent can modify this project and execute approved local tests or preview rendering. It must not use sudo, broad disk access, read secrets, enable remote access, or change global system settings. The owner should explicitly approve dependency installs, network operations, any destructive action, push/merge and final publication. Keep work in a dedicated branch or worktree; provide diff, verification results, image paths and outstanding risks in every milestone report. Then wait for the owner's sign-off. This document is not an enforced security barrier; use the actual sandbox and account permissions too.

## Acceptance checklist for the finished film

- [ ] Approved character sheets and models; any personal reference material stays private.
- [ ] Original/properly authorized assets; no unapproved third-party asset dumps.
- [ ] 7200 frames, 24 fps, 300 seconds, one uninterrupted camera and four exact chapter markers.
- [ ] No visible camera/character intersections; resolved foot sliding and hit timing; meaningful readable choreography.
- [ ] Sunset-to-moonlight lighting, visible scale cues, polished energy severance and arena damage.
- [ ] Representative tests and reviewed renders approved by owner before full render.
- [ ] Complete sequential frame output and final video validated, visually reviewed and approved before publication.
