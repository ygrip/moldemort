# Moldemort

**Shape with intent. Move with reason.**

An open Agent Skill for procedural 3D modeling, art ideation, coherent asset families and evidence-led rigging and animation. A lightweight creative workflow: **Bob** generates geometry, **Angelo Studio** refines the scene, and measurable checks drive the next iteration.

## Install

Like [Laconic](https://github.com/ygrip/laconic), install directly from GitHub using the Agent Skills CLI. No additional npm package or subscription is required for the skill itself.

```sh
npx skills add ygrip/moldemort
npx skills add ygrip/moldemort -g -a pi
```

Omit the agent flag to choose your supported harness. For a manual installation, copy the skill folder (including scripts and references) into the harness's supported skill directory. On Pi reload and invoke `/skill:moldemort`.

## What it does

| Stage | Result |
| --- | --- |
| Art ideation | A coherent silhouette, palette/material system, reference sheet, consistent variants |
| Procedural modeling | Reproducible Bob .pipe, named parts, scale, geometry inspection and GLB |
| Studio polish | Editable Angelo/Blender scene, improved topology and PBR materials |
| Rigging | Rest/bind pose, joint hierarchy, weights, named sockets, constraints and stress poses |
| Animation | Measured samples, contact, loop seams, trajectories, visual playback |
| Delivery | Source, export, render/contact sheet, acceptance contract and evidence |

Start with: “Use Moldemort to build a stylized floating owl mascot, 1 m tall, with a consistent silhouette, expressive wings and idle/flap/land actions; export GLB for a web game. Keep source and validate each clip.”

## Prerequisites

- [Bob](https://github.com/Bndrwe/bob): installed separately; consult its release and verify checksums. Native Linux x86-64, Docker/WSL on other hosts; experimental native macOS builds are not assumed equivalent.
- [Angelo Studio](https://angelo.studio/docs): installed separately for editable polish, built on Blender. Enable local authenticated MCP/CLI only if desired. Stock Blender can run the independent audit helper; this does not prove Angelo integration.
- Python 3.11+ for the gate; Blender Python for scene measurements; [Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator) for format validation. No dependency installation is performed by Moldemort.

Try the original [lantern](examples/lantern.pipe) and [rigged owl](examples/owl.pipe) examples with their numerical contracts. [Local acceptance report](docs/acceptance.md) documents real Bob and stock Blender checks, including failures that must not pass.

Read [the workflow](SKILL.md), [research](docs/research.md) and [acceptance contract](references/evidence.md). Start from the small examples, not fixed universal tolerances. This is a creative and QA skill, not an engineering certification or automatic artistic quality guarantee.

## Scope and licensing

The skill and original helpers are MPL-2.0; the external tools are not bundled. Bob is MIT, Angelo is GPL-3.0-or-later as a whole. Their licenses and third-party assets remain separate. No upstream affiliation is implied.
