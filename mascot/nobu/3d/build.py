"""Nobu, the Nobody Builds mascot, in 3D. Everything about him is built by this file; nothing is modelled by hand.
    blender -b -P build.py                    makes nobu.blend and nobu.glb beside this file
    blender -b -P build.py -- <folder>        makes them in <folder>
render.py then makes every picture and loop from nobu.blend.

1 unit = 160 units of the logo drawing. Front is -Y, up is +Z, feet on z = 0, "R" is his right (the viewer's left).
One armature moves everything. Every pose, emotion and loop is a named action. Things that come and go (hands, bricks,
the Zs) sit on their own bone and are switched with its scale, so the .glb behaves exactly like the .blend.

TWO RULES
1. Nobu never smiles. The mouth line can only be flat or bend down: mouth_line() clamps it.
2. His eyes are always the logo's two single lines, never eyeballs. Each eye is one thick stroke on a row of small bones
   (eyeR0..12, eyeL0..12), so it can curve, tilt, stretch and droop. It can never arch upward: eye_line() clamps it."""
import bpy, bmesh, os, sys
from math import sin, cos, pi, radians, sqrt, asin, atan2, copysign
from mathutils import Vector as V, Matrix, Euler
from mathutils.geometry import delaunay_2d_cdt

INK, BLUE, SKIN, YELLOW, BRICK, BRICK_S, ZED = "091022", "2A62AB", "FDDCB7", "FECB38", "FB804C", "D15E35", "3B8BE5"   # the logo
BLUE_S, SKIN_S, YELLOW_S = "1F4C8A", "F2BE92", "EDAA1C"                                                             # their shades
PANTS, PANTS_S, PAPER, PAPER_S, MOUTH, TONGUE = "24375F", "182747", "F5F7FB", "CBD5E6", "3A1420", "E8714A"
LINE = 0.11                                                    # the logo's outline: 18.5 / 160
FPS = 20
NARM, NLEG, NEYE, NBROW, NMOUTH = 13, 5, 13, 5, 7

# ------------------------------------------------------------------ paint: flat, two tones, no lamps
def lin(h):
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)

def paint(name, col, shade=None, edge=-0.18, top=None):
    """Emission only. The shade falls where the surface turns away from a light at the viewer's upper left."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear()
    n, l = t.nodes.new, t.links.new
    out, em = n("ShaderNodeOutputMaterial"), n("ShaderNodeEmission"); l(em.outputs[0], out.inputs[0]); em.inputs[0].default_value = lin(col)
    m["color"] = col; m.diffuse_color = lin(col)
    if shade:
        g, tr, ab, dot, rng, mix = n("ShaderNodeNewGeometry"), n("ShaderNodeVectorTransform"), n("ShaderNodeSeparateXYZ"), n("ShaderNodeVectorMath"), n("ShaderNodeMapRange"), n("ShaderNodeMix")
        tr.vector_type, tr.convert_from, tr.convert_to = "NORMAL", "WORLD", "CAMERA"
        l(g.outputs["Normal"], tr.inputs[0]); l(tr.outputs[0], ab.inputs[0])
        a, c = n("ShaderNodeMath"), n("ShaderNodeCombineXYZ"); a.operation = "ABSOLUTE"
        l(ab.outputs[2], a.inputs[0]); l(ab.outputs[0], c.inputs[0]); l(ab.outputs[1], c.inputs[1]); l(a.outputs[0], c.inputs[2])
        dot.operation = "DOT_PRODUCT"; dot.inputs[1].default_value = V((-0.52, 0.70, 0.49)); l(c.outputs[0], dot.inputs[0])
        l(next(o for o in dot.outputs if o.type == "VALUE"), rng.inputs[0]); rng.inputs[1].default_value, rng.inputs[2].default_value = edge - .012, edge + .012
        mix.data_type = "RGBA"; l(rng.outputs[0], mix.inputs[0]); s = [q for q in mix.inputs if q.type == "RGBA"]
        s[0].default_value, s[1].default_value = lin(shade), lin(col); last = next(q for q in mix.outputs if q.type == "RGBA"); l(last, em.inputs[0])
        if top:                                                # faces that look up are a little lighter, so a block reads as a block
            z, gt, mx = n("ShaderNodeSeparateXYZ"), n("ShaderNodeMath"), n("ShaderNodeMix"); l(g.outputs["Normal"], z.inputs[0]); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = .7; l(z.outputs[2], gt.inputs[0])
            mx.data_type = "RGBA"; l(gt.outputs[0], mx.inputs[0]); q = [q for q in mx.inputs if q.type == "RGBA"]; l(last, q[0]); q[1].default_value = lin(top); l(next(q for q in mx.outputs if q.type == "RGBA"), em.inputs[0])
    return m

MAT = {}
def materials():
    MAT.clear(); p = lambda k, *a, **q: MAT.__setitem__(k, paint("Nobu " + k, *a, **q))
    p("ink", INK); p("blue_s", BLUE_S); p("blue", BLUE, BLUE_S); p("skin", SKIN, SKIN_S, edge=-.42); p("skin_s", SKIN_S)
    p("yellow", YELLOW, YELLOW_S, edge=-.12); p("brick", BRICK, BRICK_S, edge=.10, top="FFA078"); p("pants", PANTS, PANTS_S); p("boot", BRICK_S, "A9472A")
    p("paper", PAPER, PAPER_S); p("zed", ZED); p("mouth", MOUTH); p("tongue", TONGUE)
    p("line", INK); MAT["line"].use_backface_culling = True

# ------------------------------------------------------------------ mesh helpers
RIG = {}                                                       # object -> function(co) -> {bone: weight}
def spow(v, e): return copysign(abs(v) ** e, v)
def smooth(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def spline(pts, n=10):
    P = [V(p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n): t = k / n; out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]

def spread(prefix, n, t):                                       # soft weights over the three nearest bones of a row, so it bends in a curve, not in corners
    i = int(t + .5); f = t - i; w = {}
    for k, v in ((i - 1, .5 * (.5 - f) ** 2), (i, .75 - f * f), (i + 1, .5 * (.5 + f) ** 2)): b = f"{prefix}{min(n - 1, max(0, k))}"; w[b] = w.get(b, 0) + v
    return w
def clean(me):
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
def mesh(name, verts, faces, mat, bone, line=0.0, swap=False):
    """bone: a bone name, or function(co) -> weights. swap: the ink line shrinks with the bone (for parts that can hide)."""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate(); clean(me)
    return finish(name, me, mat, bone, line, swap)
def finish(name, me, mat, bone, line, swap):
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(MAT[mat])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); RIG[ob] = (bone if callable(bone) else (lambda c, b=bone: {b: 1.0}), swap)
    if line:
        me.materials.append(MAT["line"]); md = ob.modifiers.new("Ink line", "SOLIDIFY")
        md.thickness, md.offset, md.use_flip_normals, md.material_offset, md.use_rim = line, 1, True, 1, False
    return ob
def surf(f, nu, nv, closed=True):
    cols = nu if closed else nu + 1; P = [V(f(i / nu, j / nv)) for j in range(nv + 1) for i in range(cols)]
    return P, [(j * cols + i, j * cols + (i + 1) % cols, (j + 1) * cols + (i + 1) % cols, (j + 1) * cols + i) for j in range(nv) for i in range(nu)]
def ball(at, r, e=1.0, R=None, nu=40, nv=24):
    R = R or Matrix.Identity(3)
    def f(u, v):
        a, b = u * 2 * pi, (v - .5) * pi
        return V(at) + R @ V((r[0] * spow(cos(b), e) * spow(cos(a), e), r[1] * spow(cos(b), e) * spow(sin(a), e), r[2] * spow(sin(b), e)))
    return surf(f, nu, nv)
def tube(pts, rad, n=14, flat=1.0, up=(0, 1, 0)):
    """A tube through pts with round ends. rad: number or function(0..1)."""
    pts = [V(p) for p in pts]; R = rad if callable(rad) else (lambda t: rad); P, L = [], len(pts) - 1; up = V(up)
    fr = lambda i: (pts[min(i + 1, L)] - pts[max(i - 1, 0)]).normalized()
    ring = [(pts[0] - fr(0) * R(0) * cos(k * pi / 10), fr(0), R(0) * max(.02, sin(k * pi / 10))) for k in range(5)]
    ring += [(pts[i], fr(i), R(i / L)) for i in range(L + 1)]
    ring += [(pts[L] + fr(L) * R(1) * sin(k * pi / 10), fr(L), R(1) * max(.02, cos(k * pi / 10))) for k in range(1, 6)]
    for c, d, r in ring:
        a = d.cross(up); a = a.normalized() if a.length > 1e-3 else up.orthogonal().normalized(); b = d.cross(a)
        P += [c + a * r * cos(2 * pi * j / n) + b * r * flat * sin(2 * pi * j / n) for j in range(n)]
    m = len(ring); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    return P, F + [tuple(range(n)), tuple(range(m * n - n, m * n))]
def merge(*parts):
    P, F = [], []
    for p, f in parts: k = len(P); P += list(p); F += [tuple(i + k for i in q) for q in f]
    return P, F
def fuse(name, parts, mat, bone, voxel=.03, rounds=6, line=0.0, swap=False):
    """Join overlapping shapes into one skin."""
    P, F = merge(*parts); me = bpy.data.meshes.new("tmp"); me.from_pydata([tuple(v) for v in P], [], F); clean(me)
    ob = bpy.data.objects.new("tmp", me); bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new("r", "REMESH"); md.mode, md.voxel_size = "VOXEL", voxel
    md = ob.modifiers.new("s", "SMOOTH"); md.factor, md.iterations = .5, rounds
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); new.name = name
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); new.materials.clear()
    return finish(name, new, mat, bone, line, swap)
def patch(name, poly, to3d, mat, bone, step=.05, thick=False, swap=True):
    """A flat outline drawn on a curved surface. to3d(x, y, side) places it; side 1 is the outer skin when thick."""
    pts = [V((p[0], p[1])) for p in poly]; n = len(pts); x0, x1 = min(p.x for p in pts), max(p.x for p in pts); y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
    def inside(q):
        c = False
        for i in range(n):
            a, b = pts[i], pts[i - 1]
            if (a.y > q.y) != (b.y > q.y) and q.x < (b.x - a.x) * (q.y - a.y) / (b.y - a.y) + a.x: c = not c
        return c
    def far(q): return min(((q - a) - (b - a) * max(0, min(1, (q - a).dot(b - a) / max(1e-9, (b - a).length_squared)))).length for a, b in zip(pts, pts[1:] + pts[:1])) > step * .35
    grid = [q for i in range(int((x1 - x0) / step) + 1) for j in range(int((y1 - y0) / step) + 1) for q in [V((x0 + step * (i + .5), y0 + step * (j + .5)))] if inside(q) and far(q)]
    vs, _, fs, *_ = delaunay_2d_cdt(pts + grid, [], [list(range(n))], 1, 1e-5); m = len(vs)
    if not thick: return mesh(name, [to3d(p.x, p.y, 0) for p in vs], fs, mat, bone, 0, swap)
    edge = {(a, b) for f in fs for a, b in zip(f, f[1:] + f[:1])}; rim = [(a, b, b + m, a + m) for a, b in edge if (b, a) not in edge]
    return mesh(name, [to3d(p.x, p.y, 0) for p in vs] + [to3d(p.x, p.y, 1) for p in vs], [tuple(f) for f in fs] + [tuple(i + m for i in f) for f in fs] + rim, mat, bone, 0, swap)

# ------------------------------------------------------------------ head. Origin: middle of the hat's rim plane
HEAD = V((0, 0, 3.17))
SK, SKC = V((.97, .93, .90)), V((0, 0, -.32))                    # skull half sizes and centre
def skull_r(z): h = (z - SKC.z) / SK.z; return max(0, 1 - abs(h) ** 2.5) ** (1 / 2.5) * (1 + .05 * smooth(.1, -.55, h))
def skull(a, z, lift=0.0):                                     # a: 0 = front, + = viewer's right
    r = skull_r(z); return HEAD + V(((SK.x * r + lift) * sin(a), -(SK.y * r + lift) * cos(a), z))
def face(x, z, lift=0.0): return skull(asin(max(-1, min(1, x / (SK.x * max(.05, skull_r(z)))))), z, lift)
def face_normal(x, z): e = .02; return ((face(x + e, z) - face(x - e, z)).cross(face(x, z + e) - face(x, z - e))).normalized()
EYE_X, EYE_Z, MOUTH_Z = .345, -.63, -.905

def build_head():
    mesh("Head", *surf(lambda u, v: skull(u * 2 * pi, SKC.z + SK.z * sin((v - .5) * pi)), 72, 44), "skin", "head", LINE)
    for s, n in ((-1, "R"), (1, "L")):
        R = Matrix.Rotation(s * radians(-20), 3, "Z") @ Matrix.Rotation(s * radians(8), 3, "Y")
        mesh("Ear " + n, *ball(HEAD + V((s * 1.05, .0, -.53)), (.19, .15, .27), R=R), "skin", "head", LINE)
    # hair: the logo's fringe, wrapped round the head. (angle in degrees, height below the hat)
    front = [(-62, -.30), (-59, -.44), (-52, -.60), (-46, -.62), (-39, -.50), (-33, -.31), (-28, -.17), (-20, -.23), (-8, -.30), (4, -.33), (11, -.31), (12.5, -.26), (8, -.19),
             (18, -.25), (31, -.31), (39, -.29), (40, -.24), (35, -.17), (48, -.25), (53, -.38), (57, -.50), (63, -.51), (67, -.42), (70, -.28)]
    back = [(84, -.24), (97, -.30), (104, -.66), (110, -.94), (117, -1.02), (124, -.96), (133, -.96), (141, -1.03), (149, -.93), (160, -1.02), (170, -1.10), (178, -1.12), (186, -1.02), (196, -.94), (207, -1.05), (216, -1.02),
            (225, -.98), (235, -1.03), (243, -1.0), (251, -.70), (259, -.34), (272, -.24), (298, -.30)]
    low = spline([V((a / 60, z, 0)) for a, z in front + back], 5); lo, hi = low[0].x, low[-1].x
    def lock(x, z, side):
        a = radians(x * 60); d = abs((a + pi) % (2 * pi) - pi); return skull(a, z, -.03 if not side else .035 + .075 * smooth(-.35, -.9, z) * smooth(1.6, 2.2, d))
    patch("Hair", [(p.x, p.y) for p in low] + [(hi - (hi - lo) * k / 60, .42) for k in range(61)], lock, "ink", "head", step=.07, thick=True, swap=False)
    for a, z, tip, r in ((158, -.88, (.10, -.27), .14), (188, -.90, (.13, -.26), .14), (212, -.86, (.12, -.28), .13)):   # loose ends at the nape
        p = skull(radians(a), z, -.02); d = V((sin(radians(a)), -cos(radians(a)), 0)); s = d.cross(V((0, 0, 1)))
        mesh("Hair end", *tube(spline([p, p + d * tip[0] * .5 + V((0, 0, tip[1] * .6)), p + d * tip[0] * 1.15 + s * .05 + V((0, 0, tip[1]))], 6), lambda t, r=r: r * (1 - .72 * t)), "ink", "head")
    build_hat(); build_face()

HX, HY, HZ = 1.0, 1.08, 1.06
def dome(x, el, k=1.0):                                        # x across, el 0 at the front rim, 90 on top, 180 at the back
    q = max(0, 1 - abs(x / HX) ** 2.2) ** (1 / 2.2); e = min(el, 180 - el); rib = .085 * smooth(.36, .29, abs(x)) * smooth(20, 44, e); c, s = cos(radians(el)), sin(radians(el))
    return HEAD + V((x * k, -(HY * q * spow(c, .95) + rib * c) * k, (HZ * q * spow(max(0, s), .92) + rib * s) * k))
def build_hat():
    xs = sorted({round(HX * sin(pi * (i / 64 - .5)), 4) for i in range(65)} | {s * x for s in (-1, 1) for x in (.28, .30, .32, .34, .36, .38)})
    mesh("Hat", *surf(lambda u, v: dome(xs[round(u * (len(xs) - 1))], v * 180), len(xs) - 1, 96, closed=False), "yellow", "hat", LINE)
    for s in (-1, 1): mesh("Hat line", *tube([dome(s * .335, e, 1.012) for e in range(24, 158, 3)], .060, up=(1, 0, 0), flat=.8), "ink", "hat")
    vis = lambda a: max(0, cos(a)) ** 2
    def brim(u, v):
        a, b = 2 * pi * u, 2 * pi * v; w = .125 + .075 * vis(a); r = w - .03 + (w if cos(b) > 0 else w + .14) * spow(cos(b), .8)
        return HEAD + V(((HX + r) * sin(a), -(HY + r) * cos(a), .055 + .082 * spow(sin(b), .8) - .03 * vis(a) * (1 + cos(b)) / 2))
    mesh("Hat brim", *surf(brim, 144, 32), "yellow", "hat", LINE)
    mesh("Hat inside", [HEAD + V((1.02 * sin(2 * pi * k / 60), -1.1 * cos(2 * pi * k / 60), -.02)) for k in range(60)], [tuple(range(60))], "ink", "hat")

def pen(name, prefix, n, r):
    """One thick rounded line on n small bones in a row. It rests as a straight line in front of the face; the pose bends it."""
    c = REST_PEN[prefix]; L = PEN_LEN[prefix]
    def w(co): return spread(prefix, n, min(n - 1, max(0, ((co.x - c.x) / L + .5) * (n - 1))))
    mesh(name, *tube([c + V((L * (k / 48 - .5), 0, 0)) for k in range(49)], r, n=16, flat=.45), "ink", w, swap=True)
REST_PEN = {"eyeR": HEAD + V((-EYE_X, -1.0, EYE_Z)), "eyeL": HEAD + V((EYE_X, -1.0, EYE_Z)), "browR": HEAD + V((-EYE_X, -1.0, -.45)), "browL": HEAD + V((EYE_X, -1.0, -.45)), "mouth": HEAD + V((0, -1.0, MOUTH_Z))}
PEN_LEN = {"eyeR": .32, "eyeL": .32, "browR": .24, "browL": .24, "mouth": .20}
PEN_N = {"eyeR": NEYE, "eyeL": NEYE, "browR": NBROW, "browL": NBROW, "mouth": NMOUTH}
def oval(cx, cz, rx, rz, n=40): return [(cx + rx * cos(2 * pi * k / n), cz + rz * sin(2 * pi * k / n)) for k in range(n)]
def build_face():
    for p, r in (("eyeR", .060), ("eyeL", .060), ("browR", .038), ("browL", .038), ("mouth", .042)): pen({"eyeR": "Eye R", "eyeL": "Eye L", "browR": "Brow R", "browL": "Brow L", "mouth": "Mouth line"}[p], p, PEN_N[p], r)
    put = lambda name, poly, mat, lift: patch(name, poly, lambda x, z, _: face(x, z, lift), mat, "mouth_open", .03)       # full size = a full yawn
    put("Mouth open", oval(0, MOUTH_Z, .175, .20), "ink", .020); put("Mouth inside", oval(0, MOUTH_Z, .128, .152), "mouth", .028); put("Tongue", oval(0, MOUTH_Z - .085, .088, .055), "tongue", .036)
    for s, n in ((-1, "R"), (1, "L")):                         # the grumpy huff
        c = PUFF[n]; fuse("Puff " + n, [ball(c, (.10, .08, .085)), ball(c + V((s * .11, 0, .03)), (.08, .07, .07)), ball(c + V((s * .08, 0, -.055)), (.07, .06, .06))], "paper", "puff" + n, .02, 2, .05, True)
PUFF = {"R": HEAD + V((-.22, -1.12, -.76)), "L": HEAD + V((.22, -1.12, -.76))}

# ------------------------------------------------------------------ body
def torso(a, z, lift=0.0):
    t = (z - .72) / 1.45                                       # 0 hem, 1 neck
    w = .75 + .06 * sin(pi * min(1, t * 1.5)) - .30 * smooth(.52, 1.05, t) - .05 * smooth(.16, .0, t); d = .66 + .07 * sin(pi * min(1, t * 1.3)) - .22 * smooth(.55, 1.05, t) - .04 * smooth(.16, 0, t)
    return V(((w + lift) * spow(sin(a), .9), -(d + lift) * spow(cos(a), .9), z))
def spine(c): k = smooth(.95, 1.6, c.z); return {"hips": 1 - k, "breath": k}
def build_body():
    P, F = surf(lambda u, v: torso(u * 2 * pi, .72 + 1.45 * v), 72, 30); n = len(P); P += [V((0, 0, .72)), V((0, 0, 2.17))]
    F += [(k, (k + 1) % 72, n) for k in range(72)] + [(n - 72 + k, n - 72 + (k + 1) % 72, n + 1) for k in range(72)]
    mesh("Hoodie", P, F, "blue", spine, LINE)
    ink = lambda name, pts, r=.036, b=spine: mesh(name, *tube(pts, r, n=10), "ink", b)
    ink("Hem line", [torso(k * pi / 40, .90, -.012) for k in range(81)])
    T = lambda x, z: torso(asin(max(-1, min(1, x / .79))), z, -.01)
    ink("Pocket", [T(*p) for p in spline([(-.46, .92, 0), (-.46, 1.06, 0), (-.42, 1.18, 0), (-.30, 1.36, 0), (-.20, 1.41, 0), (0, 1.415, 0), (.20, 1.41, 0), (.30, 1.36, 0), (.42, 1.18, 0), (.46, 1.06, 0), (.46, .92, 0)], 6) for p in [p[:2]]])
    def hood(u, v):                                            # lying on his back, its rim round the neck
        a, b = u * 2 * pi, v * 2 * pi; bk = (1 - cos(a)) / 2; r = .165 + .155 * bk ** 1.5; sag = .13 * bk ** 2
        return V(((.55 + r * cos(b)) * sin(a), -(.47 + r * cos(b) + .10 * bk ** 2) * cos(a), 2.07 + .04 * bk - sag + r * (1.05 + .35 * bk ** 2) * sin(b)))
    mesh("Hood", *surf(hood, 72, 24), "blue", "breath", LINE)
    ink("Hood line", [hood((.5 + k / 70) % 1, -.12 + .02 * abs(k) / 12) for k in range(-12, 13)], .036, "breath")
    mesh("Neck", *ball((0, .06, 2.03), (.54, .48, .17)), "blue_s", "chest")
    mesh("Hollow", *ball((0, 0, 0), (.40, .30, .44)), "ink", "hollow", swap=True)
    for s in (-1, 1):
        p = hood((s * .045) % 1, .95); q = [p] + [torso(s * a, z, .035) for a, z in ((.24, 1.86), (.27, 1.76), (.25, 1.66), (.26, 1.58))]
        mesh("Drawstring", *tube(spline(q, 6), lambda t: .032 + .018 * smooth(.8, .86, t)), "paper", "breath", .05)
    for s, n in ((-1, "R"), (1, "L")): build_arm(s, n); build_leg(s, n)

ARM_X, ARM_Z, ARM, LEG_X, LEG_Z, LEG, ANKLE = .60, 1.80, 1.22, .36, .78, .60, .18        # at rest arms and legs hang straight down
def chain(prefix, n, z0, length):
    def w(c): return spread(prefix, n, min(n - 1, max(0, (z0 - c.z) / length * n - .5)))
    return w
HANDS = ("relaxed", "open", "fist", "point", "folded")
def build_arm(s, n):
    x = s * ARM_X; w = chain(f"arm{n}", NARM, ARM_Z, ARM)
    prof = [(-.10, .05), (-.09, .16), (-.03, .235), (.06, .27), (.2, .285), (.45, .285), (.7, .30), (.82, .31), (.87, .295), (.885, .255), (.90, .25), (1.0, .245), (1.015, .225), (1.015, .12)]
    pr = spline([(r, t, 0) for t, r in prof], 5)
    mesh("Sleeve " + n, *surf(lambda u, v: (lambda p: V((x + p.x * cos(2 * pi * u), p.x * sin(2 * pi * u), ARM_Z - ARM * p.y)))(pr[round(v * (len(pr) - 1))]), 36, len(pr) - 1), "blue", w, LINE * .95)
    mesh("Cuff line " + n, *tube([(x + .245 * cos(k * pi / 20), .245 * sin(k * pi / 20), ARM_Z - ARM * .885) for k in range(41)], .034, n=8, up=(0, 0, 1)), "ink", w)
    o = V((x, 0, ARM_Z - ARM)); hand = f"hand{n}_"; X = lambda px, py, pz: o + V((-s * px, py, pz))       # px + = palm side
    cap = lambda a, b, r, r2=None: tube(spline([a, (a + b) / 2, b], 5), lambda t: r + ((r2 or r) - r) * t, n=16)
    def line(name, pts, b, skin, r=.027):
        me = bpy.data.objects[skin]; mesh(f"{name} {n}", *tube([me.closest_point_on_mesh(p)[1] for p in spline(pts, 5)], r, n=8), "ink", hand + b, swap=True)
    wrist = cap(X(0, 0, .14), X(0, 0, -.12), .13)
    # relaxed: a mitten, fingers together and a little curled
    fuse(f"Hand relaxed {n}", [wrist, ball(X(.0, .01, -.20), (.155, .21, .20)), cap(X(.0, .10, -.24), X(.07, .10, -.42), .105, .095), cap(X(.0, -.02, -.24), X(.07, -.03, -.45), .11, .10), cap(X(.03, -.15, -.13), X(.09, -.25, -.30), .085, .08)], "skin", hand + "relaxed", line=LINE * .9, swap=True)
    line("Finger line", [X(-.115, .045, -.33), X(-.075, .042, -.42), X(-.01, .035, -.505), X(.06, .035, -.52)], "relaxed", f"Hand relaxed {n}")
    # folded: the logo's hand, lying on the wall
    fuse(f"Hand folded {n}", [wrist, ball(X(-.02, .0, -.34), (.235, .27, .42)), ball(X(.01, .02, -.62), (.20, .23, .25))], "skin", hand + "folded", rounds=12, line=LINE * .9, swap=True)
    line("Folded line", [X(-.09, .32, -.36), X(-.06, .32, -.46), X(.03, .32, -.57), X(.15, .30, -.68)], "folded", f"Hand folded {n}", .046)
    # open: three fingers and a thumb
    fuse(f"Hand open {n}", [wrist, ball(X(0, .01, -.21), (.125, .215, .20)), cap(X(0, .13, -.28), X(.01, .235, -.52), .082, .078), cap(X(0, .02, -.30), X(.01, .03, -.60), .085, .08), cap(X(0, -.09, -.28), X(.01, -.165, -.54), .082, .078), cap(X(.02, -.15, -.14), X(.03, -.35, -.27), .08, .076)],
         "skin", hand + "open", voxel=.026, rounds=4, line=LINE * .9, swap=True)
    # fist, and the same with one finger out
    fist = [wrist, ball(X(.02, .0, -.24), (.175, .215, .19), .9)]; thumb = cap(X(.14, -.15, -.17), X(.185, .02, -.27), .075, .07); knuckle = lambda y: [X(-.03, y, -.435), X(.07, y, -.425), X(.155, y, -.37), X(.19, y, -.30)]
    fuse(f"Hand fist {n}", fist + [thumb], "skin", hand + "fist", line=LINE * .9, swap=True); line("Knuckle 1", knuckle(-.055), "fist", f"Hand fist {n}"); line("Knuckle 2", knuckle(.065), "fist", f"Hand fist {n}")
    fuse(f"Hand point {n}", fist + [thumb, cap(X(-.01, -.12, -.25), X(-.01, -.13, -.68), .088, .08)], "skin", hand + "point", voxel=.026, rounds=4, line=LINE * .9, swap=True); line("Point knuckle", knuckle(.065), "point", f"Hand point {n}")
def build_leg(s, n):
    x = s * LEG_X; f = "foot" + n
    prof = [(-.12, .10), (-.1, .24), (0, .30), (.3, .30), (.8, .285), (.97, .29), (1.0, .27), (1.0, .10)]; pr = spline([(r, t, 0) for t, r in prof], 5)
    mesh("Trouser " + n, *surf(lambda u, v: (lambda p: V((x + p.x * cos(2 * pi * u), p.x * sin(2 * pi * u), LEG_Z - LEG * p.y)))(pr[round(v * (len(pr) - 1))]), 36, len(pr) - 1), "pants", chain(f"leg{n}", NLEG, LEG_Z, LEG), LINE * .95)
    fuse("Boot " + n, [ball((x, .0, .18), (.23, .23, .16), .85), ball((x + s * .02, -.20, .19), (.29, .35, .175), .85)], "boot", f, line=LINE * .95)
    m = 48; P, F = surf(lambda u, v: V((x + s * .015 + .25 * spow(sin(2 * pi * u), .8), -.135 - .36 * spow(cos(2 * pi * u), .8), .03 * v)), m, 1)
    mesh("Sole " + n, P, F + [tuple(range(m)), tuple(range(m, 2 * m))], "ink", f)

# ------------------------------------------------------------------ props: the logo's wall, its loose brick, one to carry, the Zs
def brick(name, c, size, bone, R=None):
    R = R or Matrix.Identity(3); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((*size, 1)))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.05, segments=4, profile=.5, affect="EDGES"); bm.verts.index_update()
    P = [V(c) + R @ v.co for v in bm.verts]; F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    ob = mesh(name, P, F, "brick", bone, LINE, True); ob.modifiers.new("Flat sides", "WEIGHTED_NORMAL").keep_sharp = False; ob.modifiers.move(1, 0)
DEPTH = .95
def build_props():
    for i, (a, b, z) in enumerate(((-2.205, -.392, .583), (-.392, 1.277, .583), (-2.6235, -1.0983, 0), (-1.0983, .4375, 0), (.4375, 1.895, 0))):
        brick(f"Wall brick {i + 1}", ((a + b) / 2, 0, z + .2915), (b - a, DEPTH, .583), "wall")
    brick("Loose brick", (2.50, -.02, .33), (.86, .62, .47), "wall", Matrix.Rotation(radians(19.5), 3, "Y") @ Matrix.Rotation(radians(-14), 3, "Z")); brick("Brick", (0, 0, 0), (1.0, .48, .44), "brick")
    for i in range(2):
        k = .22; mesh(f"Z {i + 1}", *merge(tube([(-k * .9, 0, k), (k * .9, 0, k)], .066), tube([(k * .9, 0, k), (-k * .9, 0, -k)], .066), tube([(-k * .9, 0, -k), (k * .9, 0, -k)], .066)), "zed", f"z{i + 1}", swap=True)

# ------------------------------------------------------------------ rig
BONES = {}                                                     # name -> (head, tail, parent)
def rig():
    B = BONES; B.clear()
    def b(n, at, parent, tail=(0, 0, .3)): B[n] = (V(at), V(at) + V(tail), parent)
    b("root", (0, 0, 0), None); b("hips", (0, 0, .85), "root"); b("chest", (0, 0, 1.25), "hips"); b("breath", (0, 0, 1.5), "chest"); b("head", NECK, "chest", (0, 0, .6)); b("hat", HEAD, "head"); b("mouth_open", face(0, MOUTH_Z), "head", (0, 0, .15))
    for p, n in PEN_N.items():
        for i in range(n): b(f"{p}{i}", REST_PEN[p] + V((PEN_LEN[p] * (i / (n - 1) - .5), 0, 0)), "head", (0, 0, .06))
    for s, n in ((-1, "R"), (1, "L")):
        for i in range(NARM): b(f"arm{n}{i}", (s * ARM_X, 0, ARM_Z - ARM * i / NARM), "chest", (0, 0, -ARM / NARM))
        w = (s * ARM_X, 0, ARM_Z - ARM); b("hand" + n, w, "chest", (0, 0, -.2)); b("puff" + n, PUFF[n], "head", (0, 0, .1))
        for v in HANDS: b(f"hand{n}_{v}", w, "hand" + n, (0, 0, -.15))
        for i in range(NLEG): b(f"leg{n}{i}", (s * LEG_X, 0, LEG_Z - LEG * i / NLEG), "hips", (0, 0, -LEG / NLEG))
        b("foot" + n, (s * LEG_X, 0, ANKLE), "root", (0, -.3, 0))
    for n in ("wall", "brick", "z1", "z2"): b(n, (0, 0, 0), "root")
    b("hollow", (0, 0, 0), "root")
    ad = bpy.data.armatures.new("Nobu rig"); ob = bpy.data.objects.new("Nobu", ad); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for n, (h, t, p) in B.items():
        e = ad.edit_bones.new(n); e.head, e.tail = h, t
        if p: e.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT"); ad.display_type = "STICK"
    for o, (fn, swap) in RIG.items():
        for v in o.data.vertices:
            for n, w in fn(v.co).items():
                if w > 1e-4: (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([v.index], w, "REPLACE")
        o.parent = ob; md = o.modifiers.new("Rig", "ARMATURE"); md.object = ob
        if not swap: o.modifiers.move(len(o.modifiers) - 1, 0)  # a line drawn after bending keeps its width
    return ob
NECK = V((0, 0, 2.05))

# ------------------------------------------------------------------ posing. A pose is a dict of numbers; anything not named keeps its BASE value.
rot = lambda p=0, r=0, y=0: Euler((radians(p), radians(r), radians(y)), "XYZ").to_matrix().to_4x4()
def about(c, M): return Matrix.Translation(c) @ M @ Matrix.Translation(-V(c))
def frame(d, f):                                               # turns "down, thumb forward" into direction d with the thumb side towards f
    d = V(d).normalized(); f = V(f); f = f - d * f.dot(d); f = f.normalized() if f.length > 1e-4 else d.orthogonal().normalized(); x = f.cross(d)
    return Matrix((x, -f, -d)).transposed()
def bend(a, e, h, n, round_=.75):                              # shoulder, elbow, hand -> n points and directions along a rounded corner
    a, e, h = V(a), V(e), V(h); k = round_ * min((e - a).length, (h - e).length); p, q = e + (a - e).normalized() * k, e + (h - e).normalized() * k
    P = [a.lerp(p, i / 12) for i in range(12)] + [(1 - t) ** 2 * p + 2 * t * (1 - t) * e + t * t * q for t in [i / 24 for i in range(25)]] + [q.lerp(h, i / 12) for i in range(1, 13)]
    S = [0]
    for i in range(1, len(P)): S.append(S[-1] + (P[i] - P[i - 1]).length)
    out = []
    for j in range(n):
        s = S[-1] * (j + .5) / n; i = max(k for k in range(len(S) - 1) if S[k] <= s); out.append((P[i].lerp(P[i + 1], (s - S[i]) / max(1e-6, S[i + 1] - S[i])), (P[min(i + 2, len(P) - 1)] - P[max(i - 1, 0)]).normalized()))
    return out, S[-1], (P[-1] - P[-3]).normalized()

LIFT = .13                                                     # how far the hips stand above the rest model, for longer legs
BASE = dict(body=(0, 0, LIFT), hip=(0, 0, 0), chest=(0, 0, 0), breath=0,           # turns are (nod, tip sideways, turn) in degrees: nod + = forward, tip + = to the viewer's right, turn + = to the viewer's right
    head=(0, 0, 0), head_at=(0, 0, 0), head_free=0, hat=(0, 0, 0), hat_up=0,
    eyeR=(0, 0, .145, .085, 0), eyeL=(0, 0, .145, .085, 0),                       # x, z, half width, sag (0 = straight), tilt (+ = down towards the nose)
    browR=(0, 0, .10, 0, 0), browL=(0, 0, .10, 0, 0), brow=0, mouth=(0, 0, .07, 0), mouth_on=0, open=(0, 0), puff=(0, 0),   # mouth: x, z, half width, how far it bends DOWN
    elbowR=(-1.08, .0, 1.33), handR=(-1.10, -.12, .95), dirR=(-.02, -.12, -1), thumbR=(.25, -1, 0), gripR="relaxed",
    elbowL=(1.08, .0, 1.33), handL=(1.10, -.12, .95), dirL=(.02, -.12, -1), thumbL=(-.25, -1, 0), gripL="relaxed", free=0,   # free 1: hands stay put when the chest moves
    kneeR=(-.38, -.06, .50), footR=(-.38, 0, ANKLE), turnR=(0, 0, -8), kneeL=(.38, -.06, .50), footL=(.38, 0, ANKLE), turnL=(0, 0, 8),
    hollow=(0, 0, 0), hollow_on=0, wall=0, brick=(0, 0, 0), brick_turn=(0, 0, 0), brick_on=0, z_at=(0, 0, 0), z_on=0, z_time=0, z_still=0)
POCKET = dict(elbowR=(-1.05, -.16, 1.24), handR=(-.30, -.36, 1.12), dirR=(1, -.3, -.1), gripR="none", elbowL=(1.05, -.16, 1.24), handL=(.30, -.36, 1.12), dirL=(-1, -.3, -.1), gripL="none")

def eye_line(side, x, z, w, sag, tilt):
    sag = max(0, sag); s = -1 if side == "R" else 1; a = radians(tilt) * s; out = []          # sag below 0 would be a smiling eye
    for i in range(NEYE):
        t = 2 * i / (NEYE - 1) - 1; px, pz = w * t, sag * (t * t - .5); out.append((s * EYE_X + x + px * cos(a) - pz * sin(a), EYE_Z + z + px * sin(a) + pz * cos(a)))
    return out
def brow_line(side, x, z, w, sag, tilt):
    s = -1 if side == "R" else 1; a = radians(tilt) * s; return [(s * EYE_X + x + w * t * cos(a), -.45 + z + w * t * sin(a) - sag * (t * t)) for t in [2 * i / (NBROW - 1) - 1 for i in range(NBROW)]]
def mouth_line(x, z, w, down):
    down = max(0, down); return [(x + w * t, MOUTH_Z + z - down * (t * t - .5)) for t in [2 * i / (NMOUTH - 1) - 1 for i in range(NMOUTH)]]       # the ends can only go down

def solve(p):
    """pose -> {bone: matrix that carries the rest model to the pose}"""
    D = {"root": Matrix.Identity(4)}; T = Matrix.Translation; S = lambda c, *k: about(c, Matrix.Diagonal((*(k if len(k) == 3 else k * 3), 1)))
    turn = lambda a: rot(r=a[1]) @ rot(y=a[2]) @ rot(p=a[0])
    D["hips"] = T(p["body"]) @ about((0, 0, .85), turn(p["hip"])); D["chest"] = C = D["hips"] @ about((0, 0, 1.25), turn(p["chest"]))
    b = p["breath"]; D["breath"] = C @ S((0, .1, 1.1), 1 + .030 * b, 1 + .055 * b, 1 + .035 * b)
    D["head"] = H = T(p["head_at"]) @ about(HEAD, turn(p["head"])) if p["head_free"] else C @ T(p["head_at"]) @ about(NECK, turn(p["head"])); D["hat"] = H @ T((0, 0, p["hat_up"])) @ about(HEAD, turn(p["hat"]))
    def draw(prefix, pts, lift, k=1.0):
        n = len(pts); L = PEN_LEN[prefix]
        for i, (x, z) in enumerate(pts):
            a, c = face(*pts[max(i - 1, 0)]), face(*pts[min(i + 1, n - 1)]); d = (c - a).normalized(); N = face_normal(x, z); up = N.cross(d).normalized(); M = Matrix((d, -N, up)).transposed().to_4x4()
            D[f"{prefix}{i}"] = H @ T(face(x, z, lift)) @ M @ S((0, 0, 0), max(k, .001)) @ T(-(REST_PEN[prefix] + V((L * (i / (n - 1) - .5), 0, 0))))
    for n in "RL": draw("eye" + n, eye_line(n, *p["eye" + n]), .030); draw("brow" + n, brow_line(n, *p["brow" + n]), .014, p["brow"])
    draw("mouth", mouth_line(*p["mouth"]), .012, p["mouth_on"] if max(p["open"]) < .12 else 0)
    ox, oz = p["open"]; D["mouth_open"] = H @ T((0, -.030 * (1 - oz) if oz > .02 else 0, 0)) @ S(face(0, MOUTH_Z), max(ox, .001), max(oz, .001), max(oz, .001))
    for s, n in ((-1, "R"), (1, "L")):
        q, on = p["puff"]; D["puff" + n] = H @ T((s * 1.15 * q, -.10 * q, .03 * q)) @ S(PUFF[n], max(on, .001))
        A = Matrix.Identity(4) if p["free"] else C; R3 = A.to_3x3(); e, h = A @ V(p["elbow" + n]), A @ V(p["hand" + n]); a = C @ V((s * ARM_X, 0, ARM_Z))
        def limb(prefix, k, a, e, h, x, z0, length):
            pts, L, end = bend(a, e, h, k); f = V((0, -1, 0)) if abs(pts[0][1].y) < .9 else V((0, 0, 1))
            for i, (c, d) in enumerate(pts):
                f = (f - d * f.dot(d)).normalized(); D[f"{prefix}{i}"] = T(c) @ frame(d, f).to_4x4() @ S((0, 0, 0), 1, 1, L / length) @ T((-x, 0, -(z0 - length * (i + .5) / k)))
        limb("arm" + n, NARM, a, e, h, s * ARM_X, ARM_Z, ARM)
        D["hand" + n] = Q = T(h) @ frame(R3 @ V(p["dir" + n]), R3 @ V(p["thumb" + n])).to_4x4() @ T((-s * ARM_X, 0, -(ARM_Z - ARM)))
        for v in HANDS: D[f"hand{n}_{v}"] = Q @ S((s * ARM_X, 0, ARM_Z - ARM), 1 if p["grip" + n] == v else .001)
        limb("leg" + n, NLEG, D["hips"] @ V((s * LEG_X, 0, LEG_Z)), V(p["knee" + n]), V(p["foot" + n]), s * LEG_X, LEG_Z, LEG)
        D["foot" + n] = T(p["foot" + n]) @ turn(p["turn" + n]) @ T((-s * LEG_X, 0, -ANKLE))
    D["hollow"] = T(p["hollow"]) @ S((0, 0, 0), max(p["hollow_on"], .001)); D["wall"] = S((0, 0, 0), 1 if p["wall"] else .001); D["brick"] = T(p["brick"]) @ turn(p["brick_turn"]) @ S((0, 0, 0), 1 if p["brick_on"] else .001)
    for i in range(2):                                         # the Zs grow out of his head, drift up to the right and shrink away
        if p["z_still"]: at, k = ((.0, 0, .0), (.74, 0, .39), (0, 0, 0))[i], (1.0, 1.08, 0)[i]; r = -14
        else:
            u = (p["z_time"] + i / 2) % 1; at = (1.05 * u + .07 * sin(u * 2 * pi), 0, 1.15 * u); k = (i < 2) * p["z_on"] * (.55 + .55 * u) * smooth(0, .16, u) * smooth(1, .82, u); r = -14 + 7 * sin(u * 2 * pi)
        D[f"z{i + 1}"] = T(V(p["z_at"]) + V(at)) @ rot(r=r) @ S((0, 0, 0), max(k * (p["z_on"] > 0), .001))
    return D


# ------------------------------------------------------------------ poses
SLOUCH = dict(chest=(6, 0, 0), head=(1, 0, 0))
FLAT = dict(eyeR=(0, .0, .155, .012, -3), eyeL=(0, -.035, .155, .022, -5))                       # awake, just about: nearly straight, one lower
WALL = dict(wall=1, hollow=(.72, .86, 1.86), hollow_on=1, free=1, head_free=1, head_at=(-.56, .62, 2.55 - 3.17), head=(0, -27, 20), body=(.38, 1.35, .06), hip=(8, 8, 0), chest=(20, 14, 0),
    elbowR=(-1.78, .0, 1.42), handR=(-.43, -.24, 1.38), dirR=(1, -.02, -.02), thumbR=(0, 1, .1), gripR="folded", elbowL=(1.82, .05, 1.46), handL=(.42, .02, 1.40), dirL=(-1, -.02, -.02), thumbL=(0, 1, .1), gripL="none",
    kneeR=(.02, 1.15, .5), footR=(.02, 1.45, ANKLE), kneeL=(.74, 1.15, .5), footL=(.74, 1.45, ANKLE), z_at=(1.42, .2, 3.58), z_on=1, z_still=1)
UP = dict(z_at=(1.0, -.2, 3.75), z_on=1, z_still=1)
POSES = {
    "standing": dict(FLAT, mouth_on=1, mouth=(0, 0, .06, 0), **SLOUCH),
    "on-the-wall": WALL,
    "standing-nap": dict(UP, hip=(2, 0, 0), chest=(8, -5, 0), head=(4, -17, -4), hat=(3, -3, 0), elbowR=(-.92, -.12, 1.22), handR=(-.90, -.42, .90), dirR=(.05, -.05, -1), elbowL=(1.0, -.05, 1.22), handL=(1.04, -.30, .88), dirL=(0, -.05, -1), kneeR=(-.36, -.16, .44), kneeL=(.40, -.12, .44)),
    "carrying-a-brick": dict(FLAT, brick_on=1, brick=(0, -1.06, 1.12), brick_turn=(0, 4, 0), free=1, hip=(-7, 0, 0), chest=(-5, 2, 0), head=(12, -7, 0), mouth_on=1, mouth=(0, 0, .08, .022), eyeR=(0, -.01, .15, .01, -10), eyeL=(0, -.03, .15, .01, -12),
        elbowR=(-1.10, -.12, 1.16), handR=(-.68, -.92, 1.12), dirR=(.18, -1, .05), thumbR=(0, 0, 1), elbowL=(1.10, -.12, 1.10), handL=(.68, -.92, 1.05), dirL=(-.18, -1, .05), thumbL=(0, 0, 1), kneeR=(-.50, -.16, .44), footR=(-.46, 0, ANKLE), kneeL=(.50, -.16, .44), footL=(.46, 0, ANKLE)),
    "sitting": dict(FLAT, body=(0, .25, -.62), free=1, hip=(-6, 0, 0), chest=(12, -3, 0), head=(3, -9, 0), mouth_on=1, mouth=(0, 0, .06, 0), kneeR=(-.52, -.42, .52), footR=(-.56, -.92, ANKLE), turnR=(0, 0, -14), kneeL=(.52, -.42, .52), footL=(.56, -.92, ANKLE), turnL=(0, 0, 14),
        elbowR=(-1.02, -.10, .84), handR=(-.72, -.56, .86), dirR=(.25, -1, -.45), thumbR=(1, .2, .2), elbowL=(1.02, -.10, .84), handL=(.72, -.56, .86), dirL=(-.25, -1, -.45), thumbL=(-1, .2, .2)),
    "shrug": dict(eyeR=(0, .03, .15, .0, -8), eyeL=(0, .0, .15, .0, -8), brow=1, browR=(0, .03, .10, 0, -10), browL=(0, .03, .10, 0, -10), mouth_on=1, mouth=(0, 0, .10, .035), head=(0, 11, 0), head_at=(0, 0, -.06), chest=(0, 0, 0),
        elbowR=(-1.12, .0, 1.30), handR=(-1.42, -.42, 1.62), dirR=(-.85, -.35, .22), thumbR=(-.2, 1, .1), gripR="open", elbowL=(1.12, .0, 1.30), handL=(1.42, -.42, 1.62), dirL=(.85, -.35, .22), thumbL=(.2, 1, .1), gripL="open"),
    "pointing": dict(FLAT, mouth_on=1, mouth=(0, 0, .06, 0), chest=(5, 4, 6), head=(4, -8, 14), elbowL=(1.12, -.18, 1.55), handL=(1.62, -.42, 1.66), dirL=(1, -.22, .06), thumbL=(0, 0, 1), gripL="point"),
}

# ------------------------------------------------------------------ movement. Keys are (frame, changes, ease); each key keeps what the one before it said.
EASE = {"io": lambda t: t * t * (3 - 2 * t), "in": lambda t: t * t, "out": lambda t: 1 - (1 - t) ** 2, "lin": lambda t: t, "drop": lambda t: t ** 3, "back": lambda t: 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2}
def mixv(a, b, k): return a if isinstance(a, str) else tuple(x + (y - x) * k for x, y in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k
def player(length, start, keys, breaths=1, breath=1.0, lag=3, sway=.55, zs=0):
    """Returns pose(frame), a loop: the last key glides home to the first. The hat follows the head `lag` frames late."""
    first = dict(BASE, **start); K = [(0, first, "io")]
    for f, d, *e in keys: K.append((f, dict(K[-1][1], **d), e[0] if e else "io"))
    K.append((length, first, keys[-1][3] if keys and len(keys[-1]) > 3 else "io"))
    def raw(f):
        f %= length; i = max(k for k in range(len(K) - 1) if K[k][0] <= f); (a, p, _), (b, q, e) = K[i], K[i + 1]; k = EASE[e]((f - a) / (b - a)); return {n: mixv(p[n], q[n], k) for n in p}
    def pose(f):
        p = raw(f); old = raw(f - lag); p["hat"] = tuple(h + sway * (o - n) for h, o, n in zip(p["hat"], old["head"], p["head"]))
        p["breath"] += breath * (.5 - .5 * cos(2 * pi * breaths * f / length)); p["z_time"] = f / length * max(1, zs)
        return p
    return pose
FACE0 = dict(POCKET, **SLOUCH)                                 # the emotions: hands in the pocket, asleep unless something happens
FZ = dict(z_at=(.98, -.3, 3.55), z_on=1)
HOLD = {"asleep": 18, "sleepy": 26, "yawn": 28, "grumpy": 25, "surprised": 17, "thinking": 24, "proud": 27, "sad": 32, "lazy-wave": 22}         # the frame that is the still picture
def loops():
    A = {}
    # ---- emotions
    A["asleep"] = 60, player(60, dict(FACE0, **FZ, head=(7, -7, 0)), [(28, dict(head=(12, -10, 0), eyeR=(0, -.012, .15, .092, 0), eyeL=(0, -.012, .15, .092, 0)))], breath=1.3, zs=1)
    sl = dict(FACE0, **FLAT, mouth_on=1, mouth=(0, 0, .055, 0), head=(3, 3, 0))
    A["sleepy"] = 60, player(60, sl, [
        (24, dict(head=(15, 8, 0), eyeR=(0, -.02, .155, .025, -4), eyeL=(0, -.075, .15, .045, -8), chest=(10, 0, 0)), "in"), (34, dict(head=(27, 13, 0), eyeR=(0, -.03, .15, .07, 0), eyeL=(0, -.07, .15, .085, 0), chest=(13, 0, 0)), "in"),
        (39, dict(head=(-5, -3, 0), eyeR=(0, .045, .13, 0, 4), eyeL=(0, .045, .13, 0, 4), chest=(3, 0, 0), hat_up=.05), "back"), (46, dict(head=(1, 0, 0), eyeR=(0, .03, .145, 0, 0), eyeL=(0, .02, .145, .0, -2), chest=(6, 0, 0), hat_up=0))], breath=.6)
    squeeze = dict(eyeR=(.0, .02, .095, .0, -24), eyeL=(.0, .02, .095, .0, -24), brow=1, browR=(0, .07, .085, 0, -14), browL=(0, .07, .085, 0, -14))
    yk = lambda o: [(9, dict(head=(9, 2, 0), eyeR=(0, -.01, .14, .03, 0), eyeL=(0, -.01, .14, .03, 0))), (20, dict(squeeze, head=(-13, -5, 0), open=(.8, .85), chest=(0, 0, 0), head_at=(0, 0, .03), **o)), (27, dict(head=(-17, -7, 0), open=(.92, 1.0))), (35, dict(head=(-15, -6, 0), open=(.9, .95))),
        (43, dict(head=(6, 0, 0), open=(0, 0), eyeR=(0, -.01, .14, .05, -6), eyeL=(0, -.01, .14, .05, -6), brow=0, browR=(0, 0, .09, 0, 0), browL=(0, 0, .09, 0, 0), chest=(11, 0, 0), head_at=(0, 0, -.03), **{k: BASE[k] for k in ()}), "in")]
    A["yawn"] = 60, player(60, dict(FACE0), yk({}), breath=.3)
    cross = dict(eyeR=(.02, -.01, .165, 0, 19), eyeL=(-.02, -.01, .165, 0, 19), brow=1, browR=(.04, -.03, .12, 0, 24), browL=(-.04, -.03, .12, 0, 24), mouth_on=1, mouth=(0, .0, .095, .045))
    A["grumpy"] = 56, player(56, dict(FACE0, **cross, head=(6, 0, 0)), [(12, dict(head=(0, 0, 0), chest=(1, 0, 0), breath=1.6, mouth=(0, .01, .085, .055))), (18, dict(head=(-2, 0, 0), breath=1.9)),
        (22, dict(head=(13, 0, 0), chest=(11, 0, 0), breath=-.5, puff=(.35, 1), eyeR=(.03, -.03, .16, 0, 24), eyeL=(-.03, -.03, .16, 0, 24), browR=(.05, -.065, .12, 0, 29), browL=(-.05, -.065, .12, 0, 29), mouth=(0, .015, .10, .06)), "out"), (30, dict(head=(12, 0, 0), puff=(1, .8)), "out"), (36, dict(head=(10, 0, 0), puff=(1.2, 0)), "in"), (37, dict(puff=(0, 0)))], breath=0)
    A["surprised"] = 50, player(50, dict(FACE0), [(7, dict(head=(11, 0, 0), chest=(11, 0, 0), head_at=(0, 0, -.05), eyeR=(0, -.02, .15, .08, 0), eyeL=(0, -.02, .15, .08, 0))),
        (12, dict(head=(-8, 0, 0), chest=(-3, 0, 0), head_at=(0, 0, .07), hat_up=.34, eyeR=(0, .035, .095, .0, 0), eyeL=(0, .035, .095, .0, 0), brow=1, browR=(0, .085, .085, .018, -6), browL=(0, .085, .085, .018, -6), open=(.62, .62)), "back"),
        (17, dict(hat_up=.20, head_at=(0, 0, .04)), "out"), (21, dict(hat_up=.0, head=(-5, 0, 0)), "in"), (24, dict(hat_up=.07), "out"), (27, dict(hat_up=0), "in"), (33, dict(head=(-4, 2, 0), open=(.55, .55))), (42, dict(head=(8, 0, 0), chest=(8, 0, 0), head_at=(0, 0, 0), open=(0, 0), brow=0, eyeR=(0, -.01, .145, .06, 0), eyeL=(0, -.01, .145, .06, 0)))], breath=.3)
    A["thinking"] = 60, player(60, dict(FACE0), [(6, dict(head=(8, 4, 0), eyeR=(0, -.01, .145, .05, 0), eyeL=(0, -.01, .145, .05, 0))),
        (16, dict(head=(-3, 13, 10), chest=(5, 2, 2), eyeR=(.10, -.035, .15, .0, 0), eyeL=(.10, .055, .15, .0, 0), brow=1, browR=(.10, -.03, .10, 0, 4), browL=(.10, .10, .10, .012, 0), mouth_on=1, mouth=(.09, 0, .06, 0))),
        (30, dict(head=(-4, 15, 12), eyeR=(.115, -.035, .15, .0, 0), eyeL=(.115, .055, .15, .0, 0))), (44, dict(head=(12, 17, 6), eyeR=(.05, -.03, .145, .04, 0), eyeL=(.05, .0, .145, .03, 0), browL=(.05, .03, .10, .0, 0), brow=.7), "in"), (52, dict(head=(16, 10, 2), brow=0, mouth_on=0, mouth=(0, 0, .05, 0), eyeR=(0, -.01, .145, .085, 0), eyeL=(0, -.01, .145, .085, 0)))], breath=.8)
    A["proud"] = 60, player(60, dict(FACE0), [(7, dict(head=(10, 0, 0), chest=(9, 0, 0))), (18, dict(head=(-15, -4, 0), chest=(-9, 0, 0), breath=2.6, head_at=(0, 0, .05), mouth_on=1, mouth=(0, .02, .085, .004), brow=1, browR=(0, .05, .10, .01, 0), browL=(0, .05, .10, .01, 0), eyeR=(0, .0, .15, .075, 0), eyeL=(0, .0, .15, .075, 0),
        elbowR=(-1.18, -.10, 1.30), elbowL=(1.18, -.10, 1.30)), "back"), (34, dict(head=(-13, -4, 0), breath=2.3)), (48, dict(head=(19, 4, 0), chest=(11, 0, 0), breath=0, head_at=(0, 0, -.02), mouth=(0, 0, .06, 0), brow=0, browR=(0, 0, .10, 0, 0), browL=(0, 0, .10, 0, 0), elbowR=POCKET["elbowR"], elbowL=POCKET["elbowL"]), "in"), (53, dict(head=(13, 2, 0), mouth_on=0), "out")], breath=.3)
    low = dict(eyeR=(0, -.02, .15, .012, -23), eyeL=(0, -.02, .15, .012, -23), brow=1, browR=(0, .035, .09, 0, -24), browL=(0, .035, .09, 0, -24), mouth_on=1, mouth=(0, .02, .085, .05))
    A["sad"] = 60, player(60, dict(FACE0, **low, head=(12, -4, 0), chest=(12, 0, 0)), [(14, dict(head=(5, -4, 0), chest=(6, 0, 0), breath=1.6, head_at=(0, 0, .03))), (32, dict(head=(20, -8, 0), chest=(16, 0, 0), breath=-.6, head_at=(0, 0, -.05), eyeR=(0, -.045, .15, .02, -28), eyeL=(0, -.045, .15, .02, -28), browR=(0, .03, .09, 0, -30), browL=(0, .03, .09, 0, -30), mouth=(0, .02, .095, .06)), "io"), (44, dict(head=(18, -7, 0)))], breath=0)
    for n, (T, pose) in list(A.items()): A[n] = T, (lambda f, pose=pose: (lambda p: dict(p, head=(p["head"][0] * (.5 if p["head"][0] > 0 else 1), *p["head"][1:]), chest=(p["chest"][0] * (.5 if p["chest"][0] > 0 else 1), *p["chest"][1:]), head_at=tuple(V(p["head_at"]) + V((0, 0, .05)))))(pose(f)))      # nod half as deep in the close-ups, so the hat never hides the face
    # ---- whole-body loops
    w = dict(WALL, z_still=0, z_at=(.92, .2, 3.15)); tip = lambda n, r, z: dict(head=(n, r, 20), head_at=(-.56, .62, 2.55 - 3.17 + z))
    A["sleeping"] = 80, player(80, w, [(38, dict(tip(-1.5, -25.2, .055), body=(.38, 1.35, .12), elbowR=(-1.80, 0, 1.44), elbowL=(1.84, .05, 1.485), eyeR=(0, .006, .145, .08, 0), eyeL=(0, .006, .145, .08, 0)))], breath=1.6, zs=1, lag=5, sway=.9)
    st = dict(SLOUCH)
    A["yawning"] = 70, player(70, st, [(f + (4 if f < 30 else 8), d, *e) for f, d, *e in yk(dict(gripL="relaxed", elbowL=(1.12, -.35, 1.42), handL=(.50, -1.10, 2.04), dirL=(-.75, .10, .62), thumbL=(-.3, 1, .4)))][:4] + [(51, dict(yk({})[-1][1], elbowL=BASE["elbowL"], handL=BASE["handL"], dirL=BASE["dirL"], thumbL=BASE["thumbL"]), "io")], breath=.4)
    A["nodding-off"] = 70, player(70, dict(st, **FLAT), [(26, dict(head=(8, 6, 0), chest=(8, 2, 0), eyeR=(0, -.02, .15, .05, 0), eyeL=(0, -.05, .15, .06, 0), body=(0, 0, LIFT - .02))), (42, dict(head=(9, 11, 0), chest=(11, 4, 0), hip=(3, 0, 0), eyeR=(0, -.02, .145, .085, 0), eyeL=(0, -.02, .145, .085, 0), body=(0, 0, LIFT - .07), handR=(-1.06, -.26, .92), handL=(1.06, -.26, .92)), "in"),
        (47, dict(head=(-9, -3, 0), chest=(-3, 0, 0), hip=(-2, 0, 0), eyeR=(0, .04, .12, 0, 4), eyeL=(0, .04, .12, 0, 4), body=(0, 0, LIFT + .03), hat_up=.10, handR=(-1.20, -.10, 1.02), handL=(1.20, -.10, 1.02)), "back"), (52, dict(hat_up=0, head=(-3, 0, 0), chest=(3, 0, 0)), "in"), (58, dict(head=(2, 0, 0), handR=BASE["handR"], handL=BASE["handL"], body=(0, 0, LIFT), hip=(0, 0, 0)))], breath=.5)
    arm = lambda k: dict(elbowL=(1.20, -.10, 1.34), handL=(1.60 + .11 * k, -.36, 1.84 - .03 * abs(k)), dirL=(.10 + .42 * k, -.08, 1), thumbL=(-1, 0, .1), gripL="open")
    A["lazy-wave"] = 60, player(60, dict(st, **FLAT, **arm(-.6), mouth_on=1, mouth=(0, 0, .06, 0), chest=(6, 3, 0), head=(5, 9, 0)), [(10, dict(arm(1), head=(6, 11, 0)))
        , (22, dict(arm(-.8), head=(5, 9, 0))), (33, dict(arm(.9), head=(6, 11, 0), eyeR=(0, -.01, .15, .03, 0), eyeL=(0, -.05, .15, .05, 0))), (46, dict(arm(-.9), head=(8, 13, 0), eyeR=(0, -.02, .145, .07, 0), eyeL=(0, -.04, .145, .08, 0)))], breath=.7)
    base = dict(BASE, eyeR=(0, 0, .155, .055, 0), eyeL=(0, 0, .155, .055, 0), elbowR=(-.80, -.45, 1.66), handR=(-.62, -1.12, 1.74), dirR=(.02, -1, -.45), thumbR=(1, 0, 0), elbowL=(.80, -.45, 1.62), handL=(.62, -1.12, 1.68), dirL=(-.02, -1, -.5), thumbL=(-1, 0, 0), **dict(UP, z_still=0, z_at=(1.35, -.2, 3.55)))
    def walk(f, T=48):
        p = dict(base); a = 2 * pi * f / T; s2 = lambda x: sin(a - x)
        for n, s, o in (("R", -1, 0), ("L", 1, pi)):
            c = a + o; up = max(0, sin(c)); y = -.30 * cos(c) * -1; p["foot" + n] = (s * .36, y, ANKLE + .20 * up ** 1.5); p["turn" + n] = (-16 * up * cos(c) + 10 * max(0, sin(c + .9)) * up, 0, s * 7); p["knee" + n] = (s * .40, y * .5 - .12 - .16 * up, .47 + .12 * up)
        p["body"] = (.055 * s2(pi / 2 + .0) * -1, 0, LIFT + .045 * abs(sin(a)) - .03); p["hip"] = (4, 3 * sin(a), 5 * cos(a)); p["chest"] = (4, -3 * sin(a - .3), -4 * cos(a)); p["head"] = (3 + 2.5 * cos(2 * a - .8), -4 + 4 * sin(a - .7), 16); p["hat"] = (1.5 * cos(2 * a - 2), 2.2 * sin(a - 1.7), 0)
        for n, k in (("R", 0), ("L", 1.2)): h = p["hand" + n]; p["hand" + n] = (h[0], h[1], h[2] + .05 * sin(2 * a - k)); q = p["dir" + n]; p["dir" + n] = (q[0], q[1], q[2] - .12 * sin(2 * a - k - .7))
        p["breath"] = .5 - .5 * cos(a); p["z_time"] = f / T; return p
    A["sleepwalking"] = 48, walk
    return A

def key(ob, name, frames):
    """frames: list of poses, one per frame. Values that never change get one key."""
    B = {b.name: b.matrix_local.copy() for b in ob.data.bones}; par = {b.name: b.parent.name if b.parent else None for b in ob.data.bones}; inv = {n: m.inverted() for n, m in B.items()}
    ch = {n: [] for n in B}
    for p in frames:
        D = solve(p)
        for n in B:
            L = inv[n] @ (D[par[n]].inverted() if par[n] else Matrix.Identity(4)) @ D[n] @ B[n]; l, q, s = L.decompose(); prev = ch[n][-1][1] if ch[n] else None
            if prev and prev.dot(q) < 0: q.negate()
            ch[n].append((l, q, s))
    act = bpy.data.actions.new(name); act.use_fake_user = True; slot = act.slots.new("OBJECT", ob.name); bag = act.layers.new("Pose").strips.new(type="KEYFRAME").channelbag(slot, ensure=True); N = len(frames)
    for n in B:
        for path, idx, m in (("location", 0, 3), ("rotation_quaternion", 1, 4), ("scale", 2, 3)):
            for i in range(m):
                v = [c[idx][i] for c in ch[n]]; v = v[:1] if max(v) - min(v) < 2e-5 else v
                fc = bag.fcurves.new(f'pose.bones["{n}"].{path}', index=i); fc.keyframe_points.add(len(v)); fc.keyframe_points.foreach_set("co", [x for f, y in enumerate(v) for x in (f + 1, y)])
                for k in fc.keyframe_points: k.interpolation = "LINEAR"
                fc.update()
    act.use_frame_range = True; act.frame_start, act.frame_end = 1, max(2, N); act.use_cyclic = N > 1
def use(ob, name):
    ad = ob.animation_data or ob.animation_data_create(); ad.action = bpy.data.actions[name]; ad.action_slot = ad.action.slots[0]
def actions(ob):
    for pb in ob.pose.bones: pb.rotation_mode = "QUATERNION"
    for n, d in POSES.items(): key(ob, n, [dict(BASE, **d)])
    for n, (T, pose) in loops().items(): key(ob, n, [pose(f) for f in range(T + 1)])                                # the last frame repeats the first

# ------------------------------------------------------------------ build
def build():
    for pool in (bpy.data.objects, bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.actions, bpy.data.cameras):
        for x in list(pool): pool.remove(x)
    RIG.clear(); materials(); build_head(); build_body(); build_props(); ob = rig()
    s = bpy.context.scene; s.render.fps = FPS; s.name = "Nobu"; actions(ob); use(ob, "sleeping"); s.frame_start, s.frame_end = 1, 80; return ob
def export(path):
    """The .glb: same model and actions. The paint becomes plain matte colour, because glTF has no two-tone shader."""
    for m in MAT.values():
        t = m.node_tree; t.nodes.clear(); o, p = t.nodes.new("ShaderNodeOutputMaterial"), t.nodes.new("ShaderNodeBsdfPrincipled"); t.links.new(p.outputs[0], o.inputs[0]); c = lin(m["color"]); ink = m["color"] == INK
        p.inputs["Base Color"].default_value = (0, 0, 0, 1) if ink else c; p.inputs["Roughness"].default_value = 1; p.inputs["Specular IOR Level"].default_value = 0
        p.inputs["Emission Color"].default_value = c; p.inputs["Emission Strength"].default_value = 1 if ink else .35
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True, export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=False, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6)

if __name__ == "__main__" and bpy.app.background:
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; out = a[0] if a else os.path.dirname(os.path.abspath(__file__))
    bpy.ops.wm.read_factory_settings(use_empty=True); build()
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "nobu.blend"), compress=True)
    export(os.path.join(out, "nobu.glb")); print("BUILT", out)
