# Bob → Angelo Studio, with a reproducible handoff

## Capability probe

Use installed versions, not guessed command names. `bob spec`, `bob spec cli`, `bob spec rig`, `bob spec anim` disclose supported geometry, rig and export syntax. Bob runs natively on Linux x86-64; its official releases include checksums; macOS/Windows paths are Docker/WSL (experimental native Metal/CUDA should be checked separately). No auto-install. Record version/release digest. See [Bob upstream](https://github.com/Bndrwe/bob).

For Angelo use [external apps instructions](https://angelo.studio/docs/external-apps). The product is Blender-based, with native tools and local authenticated MCP/CLI. Start from Preferences → AI Providers → External AI apps and use the installed client's connection instructions; inspect live tool list/schema to select scene inventory, transform, material, rig, render, export tools. Do not assume a connection, unverified tool name, remote permission, or paid generation. Choose direct operations when available rather than second-agent prompt delegation. Isolate work into separate file or supported parallel part, review, then merge once. Prefer existing user settings and undo controls. Python/script execution and file import may require approval; show exact code as appropriate.

### Direct external agent mode (preferred for coding harnesses)

Angelo documentation describes a native authenticated transport with direct typed tools (no additional inner LLM) and separate agent delegation. In connected MCP sessions probe `angelo_agent_capabilities` / `angelo_inspect_scene`, query exact objects using `angelo_scene_object`, inspect views with `angelo_view`, confirm scene state using `angelo_scene_verify`, and review skeleton using `angelo_skeleton_check` when these appear in the installed tool list. For changes, prefer `angelo_scene_program` / `angelo_apply_batch` after reading the current schemas and scope; use preview/approval and check the scene delta. Direct mode lets the existing harness own creative decisions. `angelo_send` is optional delegated creative mode, not required.

For headless file mode, resolve bundled Python and CLI paths through the installation documentation (Linux, macOS, Windows differ). Example of the documented command structure:

```sh
"$ANGELO_PYTHON" -I "$ANGELO_CLI" --file /path/to/input.blend status
"$ANGELO_PYTHON" -I "$ANGELO_CLI" --file /path/to/input.blend tools
"$ANGELO_PYTHON" -I "$ANGELO_CLI" --file /path/to/input.blend call angelo_inspect_scene '{}'
```

For edit calls use a fresh `--output /path/to/revision.blend`, never in-place by default; check the actual output receipt and rerun inspection there. For a running GUI use the registered client label and the connection copied from Angelo. This syntax is documented upstream, **not tested in native Angelo** by Moldemort yet. If tools are unavailable use the manual Studio flow rather than spoofing the API.

## Bob source and preview

```sh
bob spec
bob eval --json --preview examples/lantern.pipe
bob eval --json --scene --out lantern.glb --render lantern.png examples/lantern.pipe
```

Use `--scene` when several parts must be exported (otherwise default is final part; skinned exports have their own behavior). Keep .pipe beside GLB including texture dependencies and provenance. In early passes prefer no render or low-res preview; preserve engine JSON/warnings. Do not hide leaks with a material or accept intended joined solids that only touch. Frame before expensive render. See Bob's upstream rig examples for exact syntax and limitations.

## Transfer and polish

1. Preserve original Bob GLB and .pipe; import into a new revision in Angelo via File → Import → glTF or its authenticated direct tools. Verify the scene inventory and compare sizes/material names/axes to the contract. Don't replace an existing approved .blend.
2. Plain GLB conveys core PBR, hierarchy, supported skins/clips, but some Bob materials are procedural extras; UVs may be absent. For Blender upstream Bob provides an optional importer script that reconstructs/bakes procedural materials. Read [Bob importer docs](https://github.com/Bndrwe/bob/tree/main/tools/blender), inspect pinned source, and test compatibility with installed Angelo. Do not silently run external code. As fallback rebuild materials manually in Angelo, compare renders under fixed light and bake UV maps at target resolution; review unsupported effects.
3. Refine topology, smooth shading, normals, UV and material identity. Measure actual geometry after modifiers and triangulation. For rigged assets retain binding/rest structure; when retopology changes skin mesh, transfer/repaint weights and stress test. Record any intentional changes to base geometry.
4. Save a separate .blend and export destination .glb or other appropriate format; use Khronos validator on glTF, inspect resources and reimport into a fresh scene/target engine. Re-run relevant metric gates on exported GLB. Do not assume Blender-only constraints survive export; bake actions where necessary. Review same-camera images and the destination's actual motion.

Angelo Lite is a separate lightweight native command tool described in [Angelo docs](https://angelo.studio/docs/video-conform-render-pool); use its installed `--help`/reported schema for asset check, geometry, silhouette, density, LOD and preview if available. Its AABB tests are broad phase; distinguish from per-triangle collisions. The skill does not bundle any Angelo code.

## Evidence and failure handling

Keep .pipe, Bob receipt, GLB, .blend, final export, audit contract, exact artifact SHA, render camera/lighting settings, failure logs and version info. Audit the final file with a read-only background Blender process (or compatible Angelo executable verified from its manual). If only stock Blender is tested, label it stock Blender, not Angelo. If an engine cannot run, report stage as blocked and provide a portable handoff. Never pass off a generated thumbnail as modeling proof.
