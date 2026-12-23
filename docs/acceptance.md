# Local acceptance, 23 December 2026

This is a real executable smoke/negative test, not a benchmark of model-agent performance or a native Angelo acceptance claim.

Environment: Linux x86-64; Bob v1.1.1 official release SHA-256 `ac8e9990103e0cabaada052241586de190082c1b7d0b679f98769a3d685bc47d`; stock Blender 4.3.2; Python 3.12; glTF Validator 2.0.0-dev.3.10.

- Skill frontmatter validator passed; actual Agent Skills CLI discovered exactly one skill, moldemort.
- 10 deterministic gate regressions pass, including false booleans, non-finite/missing evidence, duplicate or inverted gates, stale contract/artifact digest and contact drift failure.
- Bob built all three lantern parts and rendered 480×480; engine reported closed parts. Stock Blender imported its actual GLB and passed five dimension / triangle gates (body width 0.240 m, height 0.220 m, cap height 0.025 m, min base Z 0, body 1276 triangles). Khronos validator: zero errors/warnings.
- Bob built seven original owl shapes with actual one-second hover_loop skeleton action; all are closed according to Bob, with one near-contact warning between separate head/pupils (pupils intentionally sit over eyes; review, not suppress). 360×360 render inspected; intentionally rough blockout, not finished artwork. Stock Blender imported and saved a separate editable scene; all 16 numeric gates passed, including five core weight/coverage and influence checks, nonzero actual wing motion, contact-independent loop and 0.4 m wing-root span. Max wing angular step about 5.95 degrees, end-position error 0, rotational seam 0 degrees, sampled left velocity seam ≈0.0673 m/s. Neither eye spacing nor wing/body collision is certified by these metrics.
- Re-exported owl from stock Blender, reimported final GLB into fresh stock Blender and passed the same 16 gates. Bob owl GLB had zero validator errors/warnings. Blender re-export had zero errors and seven NODE_SKINNED_MESH_NON_ROOT warnings (parent transforms on skinned meshes not used by glTF); keep these visible and review target root/skin semantics. No Draco compression available; ordinary GLB export worked.
- Real Blender fixtures: stationary cube has valid closed topology, 0.001 m³ volume and no slide or seam failure; intentionally drifting cube fails both contact drift (0.08 m) and loop position (0.08 m), gate exit 2. Negative result is expected.

## Reproduce

From repository root, work in a fresh output folder. The installed Bob path and Blender binary must be trusted. No hosted CI is required.

```sh
python3 -m unittest discover -s tests -v
mkdir work
bob eval --json --scene --out work/lantern.glb --render work/lantern.png examples/lantern.pipe
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/blender_audit.py -- examples/prop.contract.json work/lantern-metrics.json --glb work/lantern.glb
python3 scripts/gate.py examples/prop.contract.json work/lantern-metrics.json --artifact work/lantern.glb

bob eval --json --scene --out work/owl.glb examples/owl.pipe
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/blender_audit.py -- examples/owl.contract.json work/owl-metrics.json --glb work/owl.glb
python3 scripts/gate.py examples/owl.contract.json work/owl-metrics.json --artifact work/owl.glb

blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python tests/make_motion_fixture.py -- work
blender -b --factory-startup --disable-autoexec work/stationary.blend --python-exit-code 1 --python scripts/blender_audit.py -- tests/motion.contract.json work/stationary.json
python3 scripts/gate.py tests/motion.contract.json work/stationary.json --artifact work/stationary.blend
blender -b --factory-startup --disable-autoexec work/sliding.blend --python-exit-code 1 --python scripts/blender_audit.py -- tests/motion.contract.json work/sliding.json
python3 scripts/gate.py tests/motion.contract.json work/sliding.json --artifact work/sliding.blend
# final command must exit 2
```

Remaining verification: native Angelo GUI/MCP/CLI polish, real artist sign-off on complex deforming skin, actual game-engine/mobile performance, platform-specific Bob builds, and independent agent benchmark under comparable briefs. Native Angelo was not installed in the validation environment. No assertion of universal fluidity, automatic retopology or physics simulation accuracy.
