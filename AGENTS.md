# Energy Severer — local contribution workflow

## Scope
Work in this repository only. The original five-minute one-take timeline is approved: frames 1–7200 inclusive at 24 fps, single camera, chapter markers at 1, 1441, 3457, 5473. Preserve the existing browser greybox and the reproducible Blender generator unless explicitly asked otherwise.

## Human review loop
1. Read the current branch, status, task and relevant code before modifying anything.
2. Develop on a dedicated branch or worktree; never silently overwrite manual Blender edits.
3. Run `node test.js && node viewer.test.js`.
4. Build a new .blend in the repository (or project-specific scratch directory) and run `blender -b <file> -P blender/verify.py`.
5. Render a small set of representative frames and review them visually. Report exact limitations, test outcomes and changed files. Do not infer success from the build log alone.
6. Present diffs and renders for the user's approval before merging, pushing new local changes, or publishing a finished video.

## Permission boundaries
- Only request access necessary for this project. Prefer workspace-write with human on-request approval. Do not grant yourself broader privileges, expose SSH, read credentials, or modify macOS security settings.
- Ask before installing dependencies, enabling add-ons, running third-party scripts, changing system settings, deleting outside generated artifacts, or performing network operations.
- Keep generated .blend files and full renders out of Git; preserve source scripts and intentional small review media. Never commit private reference photos, face scans, personal assets, tokens or credentials to the public repo.
- If a visual iteration is blocked, ask for the necessary reference or approval rather than inventing a personal likeness.
- Do not claim the final film is complete until all frames are rendered, the video is assembled, and the user has reviewed it.

These instructions are workflow guidance, not a replacement for the agent's actual sandbox, application permissions or approval controls.
