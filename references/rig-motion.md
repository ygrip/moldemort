# Rigging and fluid motion

## Skeleton contract

Declare named deform bones with parent relations, rest transforms, handedness, local axes, bind scale and mirrored naming, plus separate control bones/sockets. Parent graph must be acyclic; ensure armature and mesh share coordinate frame. Use fixed pivots at articulating joints for rigid parts, deforming weights for skin. Build around rest pose before posing. Preserve inverse bind matrices during export; do not apply transforms blindly after binding.

Linear blend skinning: v'(t)=sum_i w_i M_i(t) B_i^{-1} v with w_i>=0 and sum_i w_i=1, all matrices expressed in compatible coordinates. Test nonzero weights for every vertex expected to deform, max influences for destination (often four, configurable), and correct bone ownership. LBS can collapse twisting joints; dual quaternion/preserve-volume methods or corrective shape keys may help but verify exported engine support. Auto weights are a starting point, not a finishing criterion. Check weight contamination in hands, wings, cloth and near mirrored limbs.

For FK compose parent transforms; IK solves target position/orientation with joint constraints, limb-length reachability (|l1-l2|<=r<=l1+l2 for ideal planar two-link) and stable pole direction. Test maximum extension, crouch/flex, twist, reach, expressive extremes, accessory clipping and transitions. Avoid singularity pops by selecting pole and constraint limits; do not force unreachable poses.

## Measure motion in world and local space

Declare each clip's start/end frames, FPS, whether loop/in-place/root-motion, contact windows and reference length. Record actual evaluated world-space contact points, not bone controls alone. A planted toe may roll; choose heel/toe anchors and windows independently. For root-motion loops compare joint poses after subtracting expected root displacement/rotation, not world position of moving root. A loop needs continuity of pose AND velocity, except deliberate cut; a repeated first/last key alone is insufficient.

At uniform sampling dt, position changes v_i=(p_i-p_(i-1))/dt, a_i=(v_i-v_(i-1))/dt, jerk_i=(a_i-a_(i-1))/dt. Compare with intended scale/time and plot peaks; do not optimize every peak away (impacts can be intentional). For orientation q, geodesic step theta=2 acos(clamp(|dot(q_i,q_(i-1))|,0,1)); shortest path handles q and -q representing same rotation. Report degrees per step and degrees/s if useful. Use quaternion interpolation/continuous sign convention; inspect Euler flips. Seam velocity compare first and last segment velocities in same coordinate space; use expected displacement for root motion, not modulo coordinates. Sample at least each output frame and around fast motion/subframes; increase samples until peaks converge.

For contact, max horizontal distance from intended fixed anchor over stance, and minimum height against intended floor plane (account for sole/contact offset), indicate sliding/penetration. In-place cycles played with locomotion require applying travel/world root transform before contact testing. For a rolling object, compare angular displacement and translation; for cloth/ears inspect damped motion and collisions after primary animation is stable.

## Performance and visual review

Favor readable anticipation, overshoot, settle, arcs, weight shift, overlap and contrasting timing versus uniform easing. Main action leads secondary motion; check speed changes and silhouette at regular and slow playback. Inspect orthographic and final perspective contact sheets of rest, extrema, contact and transition poses. Check clips individually in fresh imported GLB, not merely the editor preview. Export named independent actions; verify actual runtime constraints/morphs/skin and root-motion convention. Use LOD/skeleton/texture budgets set by target engine; vertices, triangles, overdraw, draw calls and CPU skinning are separate metrics.

The bundled audit measures named bones or objects over a regular frame grid in a single evaluated scene/timeline. It does not infer clip selection, ground anchors, collision meshes, or root compensation. Prepare the correct action/NLA state and copy of scene for each clip; use separate contracts for different clips. Set loop checks only for in-place/fixed-origin channels; external root-motion compensation needs independent evidence. Missing measurements block acceptance, not silently pass.
