"""Read-only Blender background scene audit. Invoke with --python-exit-code 1."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector


def digest(path):
    with Path(path).open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
        return h.hexdigest()


def number(value, label, positive=False):
    if type(value) not in (int, float) or not math.isfinite(value) or (positive and value <= 0):
        raise ValueError(f"invalid {label}")
    return float(value)


def mesh_metrics(obj, depsgraph, scale, area_tol):
    instance = obj.evaluated_get(depsgraph)
    mesh = instance.to_mesh()
    try:
        if not mesh.vertices or not mesh.polygons:
            raise ValueError(f"{obj.name}: no evaluated mesh surface")
        points = [(instance.matrix_world @ v.co) * scale for v in mesh.vertices]
        if any(not all(math.isfinite(x) for x in p) for p in points):
            raise ValueError(f"{obj.name}: nonfinite evaluated vertex")
        bounds = [(min(v[i] for v in points), max(v[i] for v in points)) for i in range(3)]
        mesh.calc_loop_triangles()
        edges = defaultdict(list)
        adjacency = [set() for _ in points]
        for edge in mesh.edges:
            a, b = edge.vertices
            adjacency[a].add(b)
            adjacency[b].add(a)
            edges[tuple(sorted((a, b)))]
        for face in mesh.polygons:
            vs = list(face.vertices)
            for a, b in zip(vs, vs[1:] + vs[:1]):
                edges[tuple(sorted((a, b)))].append((a, b))
        boundary = sum(len(v) == 1 for v in edges.values())
        nonmanifold = sum(len(v) not in (1, 2) for v in edges.values())
        winding = sum(len(v) == 2 and v[0] == v[1] for v in edges.values())
        visited = set()
        components = 0
        for i in range(len(points)):
            if i in visited:
                continue
            components += 1
            visited.add(i)
            stack = [i]
            while stack:
                for n in adjacency[stack.pop()]:
                    if n not in visited:
                        visited.add(n)
                        stack.append(n)
        degenerate = 0
        volume = 0.0
        origin = points[0]  # translation makes volume summation better conditioned
        for tri in mesh.loop_triangles:
            a, b, c = (points[i] - origin for i in tri.vertices)
            if (b - a).cross(c - a).length * 0.5 <= area_tol:
                degenerate += 1
            volume += a.dot(b.cross(c)) / 6
        values = dict(width_m=bounds[0][1]-bounds[0][0], depth_m=bounds[1][1]-bounds[1][0],
                      height_m=bounds[2][1]-bounds[2][0], min_z_m=bounds[2][0],
                      vertices=len(points), triangles=len(mesh.loop_triangles),
                      boundary_edges=boundary, other_nonmanifold_edges=nonmanifold,
                      inconsistent_winding_edges=winding, loose_vertices=sum(not n for n in adjacency),
                      components=components, degenerate_triangles=degenerate,
                      material_slots=len(mesh.materials), material_ids=len({
                          mesh.materials[p.material_index].name
                          for p in mesh.polygons if p.material_index < len(mesh.materials)
                          and mesh.materials[p.material_index] is not None}))
        if boundary == nonmanifold == winding == 0 and not values["loose_vertices"]:
            values["signed_volume_m3"] = volume
    finally:
        instance.to_mesh_clear()
    armatures = [m.object for m in obj.modifiers if m.type == "ARMATURE" and m.show_viewport and m.object
                 and m.object.type == "ARMATURE"]
    if len(armatures) == 1:
        deform = {b.name for b in armatures[0].data.bones if b.use_deform}
        ids = {g.index for g in obj.vertex_groups if g.name in deform}
        weights = [[w.weight for w in v.groups if w.group in ids and w.weight > 0] for v in obj.data.vertices]
        if weights:
            values.update(skin_vertices=len(weights), unweighted_vertices=sum(not x for x in weights),
                          max_weight_sum_error=max(abs(sum(x)-1) for x in weights),
                          max_influences=max(map(len, weights)))
    return values


def frame_grid(start, end, step):
    start, end, step = number(start, "start"), number(end, "end"), number(step, "step", True)
    span = (end - start) / step
    if span < 1 or span > 10000 or abs(span-round(span)) > 1e-7:
        raise ValueError("motion frame grid must contain 2–10001 uniformly spaced samples including end")
    return [start + i*step for i in range(round(span)+1)]


def pose_point(obj, spec, scale):
    matrix = obj.matrix_world
    offset = Vector(spec.get("offset_m", [0, 0, 0])) / scale
    if "bone" in spec:
        if obj.type != "ARMATURE" or spec["bone"] not in obj.pose.bones:
            raise ValueError(f"missing pose bone {spec['bone']} on {obj.name}")
        bone = obj.pose.bones[spec["bone"]]
        endpoint = spec.get("endpoint", "head")
        if endpoint not in ("head", "tail"):
            raise ValueError("endpoint must be head or tail")
        anchor = bone.head if endpoint == "head" else bone.tail
        point = matrix @ (anchor + bone.matrix.to_3x3() @ offset)
        quat = (matrix @ bone.matrix).to_quaternion().normalized()
    else:
        point = matrix @ offset
        quat = matrix.to_quaternion().normalized()
    return point * scale, quat


def angle(a, b):
    return math.degrees(2 * math.acos(max(0, min(1, abs(a.dot(b))))))


def motion_metrics(scene, spec, scale):
    frames = frame_grid(spec["start"], spec["end"], spec["step"])
    dt = spec["step"] * scene.render.fps_base / scene.render.fps
    tracks = spec["tracks"]
    if not isinstance(tracks, dict) or not tracks:
        raise ValueError("motion requires named tracks")
    series = {label: [] for label in tracks}
    for frame in frames:
        scene.frame_set(math.floor(frame), subframe=frame-math.floor(frame))
        deps = bpy.context.evaluated_depsgraph_get()
        for label, track in tracks.items():
            obj = scene.objects.get(track["object"])
            if obj is None:
                raise ValueError(f"missing motion object {track['object']}")
            series[label].append(pose_point(obj.evaluated_get(deps), track, scale))
    out = {}
    for label, samples in series.items():
        track = tracks[label]
        positions, rotations = zip(*samples)
        vel = [(b-a)/dt for a, b in zip(positions, positions[1:])]
        acc = [(b-a)/dt for a, b in zip(vel, vel[1:])]
        jerk = [(b-a)/dt for a, b in zip(acc, acc[1:])]
        metrics = dict(samples=len(samples), max_step_m=max(v.length*dt for v in vel),
                       max_speed_m_s=max(v.length for v in vel),
                       loop_position_error_m=(positions[-1]-positions[0]).length,
                       loop_rotation_error_deg=angle(rotations[0], rotations[-1]),
                       max_rotation_step_deg=max(angle(a, b) for a, b in zip(rotations, rotations[1:])))
        if len(vel) >= 2:
            metrics["loop_velocity_error_m_s"] = (vel[-1]-vel[0]).length
            metrics["max_accel_m_s2"] = max(v.length for v in acc)
        if jerk:
            metrics["max_jerk_m_s3"] = max(v.length for v in jerk)
        if "contact" in track:
            lo, hi = track["contact"]
            selected = [p for f, p in zip(frames, positions) if lo-1e-7 <= f <= hi+1e-7]
            if hi <= lo or len(selected) < 2 or not all(any(abs(t-f)<1e-7 for f in frames) for t in (lo, hi)):
                raise ValueError(f"{label}: contact requires two or more samples and grid-aligned endpoints")
            first = selected[0]
            metrics["contact_drift_m"] = max(math.hypot(p.x-first.x,p.y-first.y) for p in selected)
            if "floor_m" in track:
                floor = number(track["floor_m"], "floor_m")
                metrics["penetration_m"] = max(0.0, floor-min(p.z for p in selected))
        out.update({f"motion.{label}.{k}": v for k, v in metrics.items()})
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("contract", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--glb", type=Path)
    args = p.parse_args(sys.argv[sys.argv.index("--")+1:])
    contract_sha = digest(args.contract)
    contract = json.loads(args.contract.read_text())
    if contract.get("schema_version") != 1:
        raise ValueError("unsupported contract schema")
    artifact = args.glb or (Path(bpy.data.filepath) if bpy.data.filepath else None)
    if artifact is None or not artifact.is_file():
        raise ValueError("open a saved .blend or supply --glb")
    sha = digest(artifact)
    if args.glb:
        if args.glb.suffix.lower() != ".glb":
            raise ValueError("--glb requires a .glb file")
        if bpy.data.filepath:
            raise ValueError("GLB audit needs a fresh background scene, not an open .blend")
        # Remove default primitives only from disposable scene.
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete()
        bpy.ops.import_scene.gltf(filepath=str(args.glb.resolve()))
    scene = bpy.context.scene
    scale = number(contract["meters_per_unit"], "meters_per_unit", True)
    area_tol = number(contract.get("degenerate_area_m2", 1e-12), "degenerate_area_m2", True)
    names = contract["objects"]
    if not isinstance(names, list) or not names or len(set(names)) != len(names):
        raise ValueError("objects must be nonempty unique mesh names")
    # For animated scenes inspect geometry at declared clip start, not arbitrary saved frame.
    if "motion" in contract:
        frame = number(contract["motion"]["start"], "start")
        scene.frame_set(math.floor(frame), subframe=frame-math.floor(frame))
    deps = bpy.context.evaluated_depsgraph_get()
    metrics = {}
    for name in names:
        obj = scene.objects.get(name)
        if obj is None or obj.type != "MESH":
            raise ValueError(f"missing mesh {name}; available: {[o.name for o in scene.objects if o.type == 'MESH']}")
        metrics.update({f"objects.{name}.{k}": v for k, v in mesh_metrics(obj, deps, scale, area_tol).items()})
    if "landmarks" in contract:
        # Point positions in the declared common world coordinate frame. Rest
        # comparison requires identical framing/axes; never auto-align away scale.
        landmarks = contract["landmarks"]
        if not isinstance(landmarks, dict) or not landmarks:
            raise ValueError("landmarks must be a nonempty mapping")
        points = {}
        for label, spec in landmarks.items():
            node = scene.objects.get(spec["object"])
            if node is None:
                raise ValueError(f"missing landmark object {spec['object']}")
            point, _ = pose_point(node.evaluated_get(deps), spec, scale)
            points[label] = point
            for axis, coordinate in zip("xyz", point):
                metrics[f"landmarks.{label}.{axis}_m"] = coordinate
        for label, pair in contract.get("distances", {}).items():
            if len(pair) != 2 or pair[0] == pair[1]:
                raise ValueError(f"distance {label} requires two distinct landmarks")
            metrics[f"distances.{label}.m"] = (points[pair[0]]-points[pair[1]]).length
    if "motion" in contract:
        metrics.update(motion_metrics(scene, contract["motion"], scale))
    if digest(artifact) != sha or digest(args.contract) != contract_sha:
        raise ValueError("source artifact or contract changed during audit")
    result = {"schema_version": 1, "artifact_sha256": sha, "contract_sha256": contract_sha,
              "tool": f"Blender-compatible bpy {bpy.app.version_string}",
              "meters_per_unit": scale, "metrics": metrics}
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2, allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    main()
