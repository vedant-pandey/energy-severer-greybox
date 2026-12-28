# Production pass 02 — Blender scene

A reproducible Blender 4.3+ animation generated from the approved browser greybox. No third-party models, textures or assets are required. The protagonist is an original long-haired, bearded swordsman as a temporary stand-in; replace his facial features once reference photos are available. The opponent is an original 2.13 m armoured challenger.

## Build on macOS

Install Blender 4.3+ and Node.js if needed. From the repository root:

```bash
"/Applications/Blender.app/Contents/MacOS/Blender" -b -P blender/build.py -- --output ./blender/energy-severer.blend
```

On Linux, substitute `blender` for the application path. Open the generated .blend file in Blender, use camera view (Numpad 0), and scrub or play the timeline. Use solid/material preview mode for faster playback; the full animation is configured for offline Cycles rendering.

Build with a single rendered preview (e.g., the sustained beam section):

```bash
blender -b -P blender/build.py -- --output /tmp/energy-severer.blend --preview 4321 --preview-output /tmp/beam.png
blender -b /tmp/energy-severer.blend -P blender/verify.py
```

The build samples the deterministic 24 fps greybox every six frames by default, with interpolation between samples, including the exact final frame. For denser animation curves use `--stride 3` or `--stride 1` (larger, slower files). The source timeline is zero-based; Blender's timeline is 1–7200 inclusive, including shot markers at 1, 1441, 3457 and 5473. There is one camera and no camera changes. Lens values use a 36 mm sensor.

## What is present

- Custom procedural geometric character meshes with individual articulated upper/lower arms, legs, heads, coat, hair locks, beard, boots, and a modelled sword.
- One continuous animated perspective camera, four chapter markers, a 30 m modular arena and a 1 m reference stone.
- Procedural grass and surrounding hills, animated damage and debris, changing sun and moon lighting.
- Animated physical poses, flying segments, projectile paths, sustained split beam and energy charging.
- 1920×1080 output configuration, 24 fps, 7200 frames.

The generated file is not checked into Git; the source reproduces it. The scene is an intermediate stylized 3D animatic, not a finished anime film. The models are rigid segmented geometry instead of skinned character rigs; hair, grass, armour and coat have no secondary physics, facial acting is minimal, and foot contact/attack timing is schematic. The beam split and destruction are keyframed effects rather than simulated dynamics. No music or audio is included. The 5-minute full-resolution render has not been completed.

## Next

Approve protagonist and opponent character sheets; refine rigged anatomy/facial likeness, combat key poses and hit choreography; improve cel shading/compositing and VFX; then render the full sequence to image frames and assemble a 24 fps video.

## Render checks

These are actual intermediate renders from the generated scene (not concept art).

![Close combat, frame 1760](previews/combat.jpg)

![Split beam, frame 4321](previews/beam.jpg)

## Production pass 03 — anime look development

The review branch adds original shaped loft meshes, layered swept hair, angular facial details, fitted cloth, richer armour, tapered limbs and rounded joints. Its Cycles-compatible toon BSDF, optional Freestyle outline (`--outline` build flag), sky gradient, celestial discs, improved moonlight, deflection sparks, hot energy cores and compositor glow are intermediate cartoon look-development, not hand-drawn anime or a finished rig. The reference dimensions, camera, four segments, and 7200-frame timeline remain unchanged. The antagonist is still an original armoured stand-in. The body pieces are still individually animated rigid meshes; facial expressions, skinned deformation, real contact choreography and secondary motion remain work in progress.

### Local human-in-the-loop review

```bash
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
"$BLENDER" -b -P blender/build.py -- --output blender/energy-severer.blend
"$BLENDER" -b blender/energy-severer.blend -P blender/verify.py
"$BLENDER" -b blender/energy-severer.blend -P blender/review.py -- --output renders/review --frames 1760,4321,6400 --percent 45 --samples 40
open renders/review
```

The review renderer writes PNGs and a JSON index under the ignored `renders/` directory. It also supports custom frame lists, size and sample settings. Read the repository's `AGENTS.md` for project boundaries and approval workflow. Do not add personal photographs to the public repository; retain them locally and share only when explicitly approved.

Actual phase 03 review renders:

- [Daylight combat — frame 1760](previews/phase3/frame-1760.jpg)
- [Twilight beam — frame 4321](previews/phase3/frame-4321.jpg)
- [Moonlit combat — frame 6400](previews/phase3/frame-6400.jpg)
