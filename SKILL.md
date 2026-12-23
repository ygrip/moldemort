---
name: moldemort
description: Design, procedurally build, refine and validate 3D assets, art directions, consistent asset families, characters, rigs and fluid animation using Bob and Angelo Studio (Blender). Use when creating or revising actual 3D objects, not for unrelated 2D-only art or engineering safety certification.
---

# Moldemort

Turn visual intent into a reproducible scene, not just a plausible picture. Bob is the fast procedural authoring/preview engine; Angelo is the editable production scene and polish environment. Inspect the actual 3D output and animated poses, never infer geometry from one beauty render.

## Route the job

Identify asset class (solid/prop, modular/environment, stylized organic, articulated/skinned, animation-only, art exploration) and destination (web/mobile, desktop/game, cinematic, print). Read only the relevant playbooks:

- [Art direction and family consistency](references/art-direction.md): concepts, turnarounds, visual language, variant locks and comparison.
- [Geometry and physical fundamentals](references/geometry-physics.md): scale, topology, fit, kinematics, gravity, mass and materials.
- [Rig and motion](references/rig-motion.md): bones, skinning, constraints, contact, loops, timing, secondary motion.
- [Bob → Angelo](references/toolchain.md): discover live capabilities, procedural source, export/import, polish and final evidence.
- [Evidence contract and routing](references/evidence.md): executable audits, acceptance thresholds, scene-aware memory and experiment design.

## Execute

1. **Brief → measurable contract.** Capture use case, art style/reference rights, units and coordinate frame, bounding dimensions, silhouette landmarks, named parts, joints, sockets, material IDs, motion clips, target platform budgets. Mark assumptions and symbolic stylization. Use [example audit contract](examples/prop.contract.json) or [rig contract](examples/rig.contract.json). Define gates before building; distinguish must-pass from art preferences.
2. **Explore deliberately.** For open creative work make two or three materially distinct sketches/blockouts (not merely different colors). Compare identical orthographic views, silhouette and scale. Select the design that satisfies the brief; keep an identity sheet and parameterized source. Do not mutate an approved identity silently.
3. **Build in Bob.** Discover `bob spec` and task-specific spec sections from installed version (or MCP tool listing). Write deterministic .pipe, meaningful named parts, seed/parameters where supported. Preview, inspect engine metrics and repair geometry before expensive rendering. Keep source and intermediate export. Prefer a full scene GLB for multi-part objects. Use Bob rig commands for an initial skeleton/pose only when actually supported.
4. **Polish in Angelo.** Open a separate revision, import Bob output and restore/bake material details when needed. Inspect scene coordinates and units. Retopologize for deformation rather than indiscriminately remeshing; preserve sockets, names and rest pose. For rigged objects paint/check weights, constraints, IK/FK and action names. For art refine major forms, hierarchy, roughness, color, light and camera before tiny detail. Discover actual local MCP/CLI tools; do not invent a tool or switch to a paid service automatically.
5. **Measure & iterate.** Audit the actual imported/final file using the scripts below, validate exported glTF with Khronos validator, render front/side/back/three-quarter and stress poses. For animation compare contact anchors, seam position/velocity, and motion trajectories at explicit sample intervals plus normal-speed and slow playback. Change one cause at a time; rerun relevant gates and compare to previous revision. Stop at acceptance, or after three no-improvement repair passes and explain the precise blocker. Do not weaken a tolerance merely to pass.
6. **Deliver reproducible evidence.** Provide editable .pipe + .blend (if produced), final .glb or appropriate format, renders/turntable/clip, brief/contract, measured report, versions, file hashes, known limitations. No claim of fluidity solely from a smooth spline, of watertightness from a render, or of physics validation from an aesthetic resemblance.

## Deterministic helpers

Scripts are local-only, do not install tools, start cloud jobs, or modify the source scene. Use explicit paths and a fresh output directory.

- `python3 scripts/gate.py contract.json metrics.json --artifact asset.blend`: checks required numeric measurements against tolerances with artifact SHA-256 binding, exits 0 on measured pass, 2 on failed/missing gates, 1 on malformed input.
- `blender -b --factory-startup --disable-autoexec asset.blend --python-exit-code 1 --python scripts/blender_audit.py -- contract.json metrics.json`: inspect editable scene (Angelo equivalent only if supported). For GLB, use `blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/blender_audit.py -- contract.json metrics.json --glb asset.glb`. Audits exact named objects, dimensions, mesh topology, skin coverage, sampled motion where configured. Metrics cover selected surfaces, not all scene objects by default.
- `python3 scripts/gate.py ...` verifies the stated artifact, not a human review or full exporter conformance. Keep the independent visual and runtime checks.

When Bob or Angelo is unavailable, be explicit: continue with the available authoring/inspection stage without pretending the missing tool was exercised. Ask only for decisions that change scope, protected assets, real-world safety or paid resources. Avoid automatic execution of downloaded scripts, untrusted scenes, or modifications to external applications/settings.
