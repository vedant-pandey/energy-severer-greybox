# Energy Severer — continuous-take combat previs

A dependency-free browser greybox for a five-minute original anime-inspired sword-energy combat sequence. The tall challenger and the swordsman are simple original geometric stand-ins, not reproduced franchise character models or personal likenesses. All visuals are procedural.

## Run

Open `index.html` in a desktop browser (no build, dependencies or internet required). Alternatively run `python3 -m http.server 8000` from this directory and visit http://localhost:8000.

Play/pause with Space, move one frame with Left/Right, scrub to any exact frame, choose playback speed or jump to a planning segment. The top-down map shows the uninterrupted camera track. This is a realtime preview, not an exported video.

## Approved timing

| Segment | Time (end exclusive) | Frames (inclusive) | Count |
|---|---|---|---|
| Arrival | 00:00–01:00 | 0–1439 | 1440 |
| Unbreakable blade | 01:00–02:24 | 1440–3455 | 2016 |
| Breaking the limits | 02:24–03:48 | 3456–5471 | 2016 |
| Final severance | 03:48–05:00 | 5472–7199 | 1728 |

300 seconds × 24 fps = 7200 frames. Segment markers are not cuts. Camera trajectories are cubic splines in metres with continuously varying 24–35 mm-equivalent lens. The virtual rig follows a circular/spiral dolly-crane path; a real crew would need a surveyed cable rig or crane/remote head to achieve the full trajectory.

## Scale and scene

- Blade wielder: 1.75 m; opponent: 2.13 m (neutral placeholders).
- Arena: 30 × 30 m, 0.5 m high; reference cube: 1 m; blade: 1.25 m.
- Golden hour transitions into a compressed sunset and moonlight, not a physically accurate astronomical simulation.
- Animated choreography includes parries, energy projectiles, a divided beam, aerial blocking and the final pass. These are schematic poses and effects, not finished character animation.
- Geometry is projected with a Canvas 2D painter renderer; interpenetration/occlusion can be approximate. No audio, final models, cloth, grass motion, actual destruction physics or detailed VFX.
- The frame timeline is exact but realtime playback may skip displayed frames when the machine is busy; frame stepping evaluates each source frame individually.

## Development

`scene.js` contains the deterministic story timeline and blocking; `viewer.js` contains geometry, rendering, camera map, and playback controls; `index.html` is the interface.

```sh
node test.js
node viewer.test.js
```

Tests check 7,200 sample frames, shot allocation, bounds, camera clearance from fighter centers, motion continuity, and smoke-test actual rendering/control logic using a mock DOM and canvas. Real-browser visual testing remains needed.

## Next milestones

1. Review camera pacing and character staging in the greybox.
2. Replace placeholders with original or properly licensed assets and a rigged player likeness.
3. Refine combat choreography, collisions, energy effects and environmental destruction.
4. Render final 24 fps frames, composite, and add original sound design.

## Blender production pass

The next-stage reproducible stylized 3D scene is in [blender/](blender/README.md). The browser previs is unchanged. Build the scene locally with Blender and Node.js to inspect or edit the animation.
