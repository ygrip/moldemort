# Art direction: consistency before decoration

## Identity sheet

For a new asset, capture an orthographic front/side/back/top sheet at a fixed camera scale and neutral lighting. Record reference images only when supplied or licensed; keep attribution and do not trace another artist's protected design as an original. For a family, establish a reusable canonical sheet:

- Proportions: total height H; normalized landmarks (p_i - origin)/H; head/body and limb ratios, thickness and negative space.
- Shape language: dominant primitive vocabulary (rounded forms, angular accents), mass distribution and silhouette at thumbnail scale.
- Color: named palette in sRGB hex for intent, linear RGB for light computation. Lock color roles (base, accent, eyes, metal), not arbitrary pixel values. Compare under same exposure, tone map and illumination. For controlled color matching, use CIE Lab/Delta E 2000 with a declared white point; a render is not a measured swatch.
- Materials: stable named slots, roughness/metallic ranges, texture scale (metres/texel), normal and roughness data treated as noncolor.
- Functional invariants: named sockets, attachment clearances, pivot and scale. Preserve canonical rest pose and rig IDs across skins.
- Camera: lens/FOV, distance, target, output size and lighting rig recorded. Do not compare crops or arbitrary perspectives as if pixel-aligned.

For variants compare corresponding landmarks: RMS = sqrt(sum(||p_i-q_i||²)/N)/H after declared rigid alignment; do not normalize away required size differences. For fixed orthographic silhouette masks IoU = area(A∩B)/area(A∪B); use several views. IoU cannot assess texture or authorial quality and misses occluded geometry. Choose project tolerances based on a reference and purpose, not a universal score. Use Angelo Lite silhouette comparisons only when the installed tool supports them; otherwise generate masks locally.

## Ideation loop

1. Explore two to three different massing concepts with the same color/lighting context. Identify what each communicates and which functional limits it breaks.
2. Select or blend concepts; lock identity-critical landmarks and specific permissible deviations. Preserve parameterized geometry rather than unrelated copies.
3. Refine big shapes first, medium details second, small details last. At gameplay camera distance assess silhouette before adding microtexture. Add bevels measured relative to real scale, not camera framing.
4. Compare related models under the same lighting/turnaround and test animations in silhouette. Use a qualitative rubric (recognizability, readability, material coherence, expression, destination fit) with specific visible evidence; no fabricated numerical aesthetic score.
5. Save selected concept, rejected alternatives and reason; if an approved design changes, create a new version, not a silent replacement.

For stylized characters, squash/stretch can intentionally break rest proportions in motion; lock expressive extremes, preserve volume approximately where desired, and distinguish style from physics. Keep idle and secondary motion subordinate to the main gesture.
