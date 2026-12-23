# Geometry and physical fundamentals

Read for props, modular scenes, hard surface and physical plausibility. Use SI units unless target explicitly requires millimetres. In Bob, metre default and Z-up examples; glTF uses right-handed Y-up, metres and +Z front. Blender uses Z-up, so inspect known reference directions after import rather than adding a second conversion. Store source/export axes and scale; do not bake arbitrary rig transforms.

## Quantitative geometry

- Set a reference length L (e.g. character height or prop diagonal) and tolerance epsilon = max(abs_tol, rel_tol*L). For each declared length compare abs(actual-target), not screenshots. For procedural curved surfaces let chord error e = r*(1-cos(pi/n)); choose n >= pi/acos(1-e/r) for circular segment approximation when 0<e<r. Refine only where rendered or physical error matters.
- Mesh triangle area = 0.5*||cross(b-a,c-a)||. Near-zero triangles, loose edges, inconsistent winding and non-manifold edges require inspection. For a closed orientable mesh each edge has exactly two incident faces; count boundary (one) and other nonmanifold edges separately. A closed surface can still self-intersect; watertightness is not collision-free.
- Euler characteristic chi=V-E+F; for a connected closed orientable manifold genus=(2-chi)/2. Multiple shells must be counted separately. Signed volume=sum(dot(a,cross(b,c)))/6 over consistently oriented triangles in common coordinates. For solid components a negative/zero volume may signal wrong normals or collapse; open sheets are intentionally not solids. Do not take abs and claim orientation passed.
- CSG use intended join vs union; a mesh group is not a watertight solid. For mating parts use actual geometric distance/collision (BVH/narrow phase) rather than only bounding boxes. AABB/OBB overlaps are candidate contacts, not proof of intersection. Check component count, wall thickness, minimum clearances and opening connectivity separately.
- For deforming surfaces prefer controlled edge loops, avoid skinny triangles at joints, reserve resolution for curvature and bending; UV seam/material split increases exported vertices. Verify effective triangulated budget and UV/material state in the exported asset, not merely base polygon count.
- Modular families: define grid pitch, axis, socket names, snapping origin, pivot, and tolerance. Test three assembled pieces and negative space.

## Physics as design constraints, not certification

For uniform density rho, mass m=rho V; with distinct parts use m_i and center of mass c=sum(m_i c_i)/sum(m_i). Mesh centroid/vertex average is not physical COM. For a static rigid body on level support, gravity projection of COM inside support polygon is a necessary quasi-static balance criterion under assumptions (no extra force, friction feasible). Stability near edges requires margin; dynamic walking needs contact dynamics, not this static test.

Newtonian translation F=m a, gravity near earth a_z=-g, g≈9.81 m/s². Angular response torque tau=r×F, tau=I alpha for fixed-axis simple motion; translational kinetic E=mv²/2 and fixed-axis rotation E=I omega²/2. Uniform solid sphere I=2mr²/5; use actual mass distribution for other shapes. For a visual rolling sphere without slip, travel s=r theta; a stylized jump ballistic h=v0*t - g*t²/2 where launch/landing heights match if t=2v0/g. Friction |F_t|<=mu_s N in static contact, and bounded coefficients of restitution for passive collisions. Never infer material strength/load rating from rendering properties.

For secondary motion, mass-spring-damper m x'' + c x' + k x = F(t); natural frequency sqrt(k/m), damping ratio c/(2 sqrt(km)). Select damping and frequency to avoid oscillatory noise; simulation time step should resolve fastest motion and be refined to see if results converge. Artistic exaggeration is allowed if documented, not mislabeled as physically accurate.

## Light/material

Use energy-conserving BSDF where available. BRDF f_r relates differential incoming irradiance to outgoing radiance; integral over hemisphere of f_r*cos(theta) <= 1 for passive energy-conserving scattering. PBR roughness controls lobe width, not reflectance alone; use dielectric metalness 0 and conductor 1 when appropriate, mixed pixels for blends. At normal incidence dielectric F0=((n1-n2)/(n1+n2))² (air/glass n2~1.5 -> ~0.04). Inverse-square point-source illumination applies to point sources in clear medium; area light geometry differs. Beer-Lambert transmission T=exp(-sigma*d) for absorption in homogeneous medium, separate from scattering. Preserve linear workflow and validate imported appearance under same light/exposure; procedural textures may require baking.

## Evidence

Run Bob geometry preview/inspection before full render; measure named parts again in evaluated Blender scene. Use narrow phase collision, wall thickness or simulation checks only when the brief requires them; they are not implemented by the basic audit. Never certify fabrication, structural, ergonomic or safety performance from these checks.
