# Evidence contract and scene-aware learning

## Route using task and evidence, not one universal workflow

Adapt the core idea of Li et al., Skill-3D (2026): context-specific tool sequences and retained failure lessons. This skill does not train a model or repeat their benchmark. Choose only the necessary observations:

| Asset/task | Required evidence | Optional when warranted |
|---|---|---|
| Solid prop | named silhouettes, evaluated bounding box, edge counts, connected shells | narrow-phase collision, thickness, manufacturability review |
| Modular environment | sockets, dimensions, assembly fixtures, texel scale | LOD, scene budget, light/shadow stress |
| Organic character | identity sheet, deformed edge loops, rest landmarks | symmetry masks, corrective shapes |
| Rigid articulated | parent hierarchy, pivot coordinates, angular limits, end-effector path | contact/collision |
| Skinned animation | bound vertex coverage, sums, influences, sampled actual joints, stress poses | vertex contact mesh sampling, root-motion/dynamics |
| Art concept | comparable blockouts, selection rationale, identity lock | approved illustrative references |

A rule is tied to context: e.g. a solid needs closed edges; a cloth sheet does not. Record successes and failure causes in **project-local** memory (not global unless approved). Suggested JSONL fields: asset_class, task, tool_versions, contract_sha256, artifact_sha256, observations, failed_gate, hypothesis, single_change, after_metrics, verdict, limitation. Retrieve by exact task/asset class, destination and comparable units first; use a known failed trajectory as a counterexample. Store private references locally; do not upload automatically. Promote a lesson to shared recipes only after repeated, reviewed improvement on distinct assets and a counterexample. No claim of self-training.

## Contract (schema_version 1)

Example `examples/prop.contract.json` and `examples/rig.contract.json`. JSON:
- `objects`: exact names of mesh objects to inspect. For a glTF import use actual imported names, not guessed source symbols.
- `meters_per_unit`: explicit multiplier to convert Blender coordinates to metres. Asset units must be checked, especially if scene scale differs. Do not auto-scale.
- `degenerate_area_m2`: threshold for evaluated triangles (world-space m²); default 1e-12. Scale to asset size.
- `motion` optional: `start`, `end` frames, `step` in frames, `tracks` dictionary of labels to `{"object":"...","bone":"optional bone name","endpoint":"head|tail","offset_m":[0,0,0],"contact":[start,end],"floor_m":0}`. Omit bone for object-level tracking. Offset is a fixed local-space vector converted from metres, rotated by evaluated transform; bone head/tail positions are used when there is no offset. Endpoint head/tail applies to bone only. Contact interval is inclusive, must lie in clip, and grid must sample its endpoints. For contact use actual sole/anchor, not arbitrary anatomical point. Only measured output fields required by a gate are acceptance criteria.
- `landmarks` optional: label → same object/bone/endpoint/offset shape as a motion track, evaluated at saved frame or declared clip start; `distances` optional: label → pair of landmark labels. Use matching object/landmark names, coordinate system and frame across variants. Gate corresponding xyz coordinates or pair distances to preserve proportions and sockets. To compare RMS normalized landmark differences, compute from the two actual measurement files; no implicit alignment or resize.
- `gates`: nonempty array of `{"metric":"objects.lantern.width_m","min":0.23,"max":0.25}` (one or both inclusive bounds; numeric, finite). Use exact metric names; dotted object/track names are literal prefixes not JSON traversal. Thresholds are project-specific. Define required checks prior to art pass and don't delete failing metrics.
- Fields `brief` and `visual_checks` are human-review notes, not automated numeric gates.

Output `metrics.json` has SHA-256 of audited source file and flat numeric `metrics`. The Blender audit writes a new file, refusing overwrite. Numbers come from actual evaluated scene selected objects, in metres, not engine marketing metrics. If object missing script errors; missing or nonfinite metric fails gate. Base mesh weights inspect only deform bone groups on meshes with one armature modifier; independent rig validation still required for unbound meshes, modifiers and export.

### Metric names
`objects.<name>.` prefix:
- width_m (X), depth_m (Y), height_m (Z), min_z_m
- vertices, triangles, boundary_edges, other_nonmanifold_edges, loose_vertices, degenerate_triangles, inconsistent_winding_edges, components; evaluated index topology can report split seams for imported glTF (attribute split, not necessarily hole). Compare editable meshes before export; analyze geometric welding separately.
- signed_volume_m3 (only closed and consistently oriented mesh; do not use if topology invalid), material_slots, material_ids (count of distinct assigned material names).
- skin_vertices, unweighted_vertices, max_weight_sum_error, max_influences (original vertices, only meshes with exactly one valid armature modifier; any unweighted vertex fails when required).

`landmarks.<label>.x_m/y_m/z_m` are world-coordinate points; `distances.<label>.m` is their Euclidean separation.

`motion.<label>.` prefix:
- samples, max_step_m, max_speed_m_s, max_accel_m_s2, max_jerk_m_s3 (finite differences, only enough samples)
- loop_position_error_m, loop_velocity_error_m_s, loop_rotation_error_deg, max_rotation_step_deg (fixed origin/in-place)
- contact_drift_m (XY from first sample), penetration_m (below floor; only when contact + floor provided). Measurements on tracked points, not per-vertex mesh collisions.

The gate checks digest against a specified actual file; a manually computed report is not trusted evidence just because it names a real asset. Preserve command, tool versions and report generation; visual checks, Khronos validation, textures, actual animation export/playback and engine budget are separate. No fabricated metrics, no silent tolerance relaxation.

## Benchmark design

To evaluate improvement over an unguided agent: use matched assets (prop, modular, expressive rig, animated creature), identical model, token/time budget, tools, constraints and renderer; randomize order and keep fixture artifacts. Predeclare hard gates and separate blinded style scores. Count failed iterations, valid tool calls, actual runtime, peak resources, geometry/weight failures, contact/loop errors, and target import success. Report per-asset outcomes and median/dispersion; no claimed causal gain from single demonstration. Keep failures in evaluation set.
