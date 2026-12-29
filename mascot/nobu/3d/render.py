"""Makes every picture and loop of Nobu from nobu.blend (run build.py first).
    blender -b nobu.blend -P render.py                          everything, into the folder above this one
    blender -b nobu.blend -P render.py -- only=yawn,icon        just these names
    blender -b nobu.blend -P render.py -- part=1/3 out=<folder> a third of the work, so three can run side by side
Also needs cwebp, img2webp (brew install webp) and ffmpeg on the PATH."""
import bpy, os, sys, shutil, subprocess, tempfile, zlib
import numpy as np
import OpenImageIO as oiio
from math import sin, cos, radians
from mathutils import Vector as V

A = dict(q.split("=", 1) for q in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = A.get("out") or os.path.dirname(HERE); SCALE = float(A.get("scale", 1)); STEP = int(A.get("step", 1))
PAPER = (0xF5 / 255, 0xF7 / 255, 0xFB / 255); FPS = 20
EMOTIONS = dict(asleep=18, sleepy=25, yawn=28, grumpy=28, surprised=17, thinking=24, proud=28, sad=32)      # the frame used as the still picture
BUST = dict(hide=("Trouser", "Boot", "Sole"), box=(.16, 2.84, 4.55), elev=0)                                # box: middle x, middle z, side
LEFT = dict(yaw=0, elev=4)
LOGO = dict(yaw=9, elev=2.5)                                                                                  # a little from the right, so the brick ends show their shade like in the logo
# name -> (action, frame or None for a loop, long side in px, camera)
JOBS = {"nobu": ("on-the-wall", 1, 2048, LOGO), "icon": ("asleep", 1, 512, dict(BUST, hide=BUST["hide"] + ("Z ",), box=None, square=1))}
for n, y in (("front", 0), ("three-quarter", 38), ("side", 90), ("back", 180)): JOBS["views/" + n] = ("standing", 1, 1024, dict(yaw=y, elev=4, square=1))
for n, f in EMOTIONS.items(): JOBS["faces/" + n] = (n, f, 512, BUST); JOBS["loops/emotions/" + n] = (n, None, 512, BUST)
for n in ("on-the-wall", "standing-nap", "carrying-a-brick", "sitting", "lazy-wave", "shrug", "pointing"):
    JOBS["poses/" + n] = (n, 10 if n == "lazy-wave" else 1, 1024, dict(square=1, elev=6, yaw={"on-the-wall": 24, "sitting": 24, "carrying-a-brick": 24, "standing-nap": 14}.get(n, 0)))
for n, y in (("sleeping", 9), ("yawning", 12), ("nodding-off", 0), ("lazy-wave", 0), ("sleepwalking", 24)): JOBS["loops/" + n] = (n, None, 512, dict(square=1, elev=5, yaw=y))

S = bpy.context.scene; rig = bpy.data.objects["Nobu"]; MESHES = [o for o in S.objects if o.type == "MESH"]
def setup():
    S.render.engine = "BLENDER_EEVEE"; S.eevee.taa_render_samples = 24; S.render.film_transparent = True; S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"
    S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.render.resolution_percentage = 100; S.render.use_persistent_data = True; S.render.dither_intensity = 0
    c = bpy.data.objects.get("Camera") or bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
    if c.name not in S.collection.objects: S.collection.objects.link(c)
    c.data.sensor_fit = "HORIZONTAL"; c.data.sensor_width = 36; S.camera = c; return c
CAM = setup()
def use(name): ad = rig.animation_data or rig.animation_data_create(); ad.action = bpy.data.actions[name]; ad.action_slot = ad.action.slots[0]
def points(frames):
    out = []
    for f in frames:
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in MESHES:
            if o.hide_render: continue
            e = o.evaluated_get(dg); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", a); a = a.reshape(-1, 3); e.to_mesh_clear()
            if np.ptp(a, axis=0).max() > .03: out.append(a)
    return np.concatenate(out)
def aim(cam, frames, px):
    """Frame the figure: fixed box, or a tight fit over all the given frames."""
    hide = cam.get("hide", ()); [setattr(o, "hide_render", o.name.startswith(hide) if hide else False) for o in MESHES]
    y, e, D = radians(cam.get("yaw", 0)), radians(cam.get("elev", 0)), 26; mid = V((0, 0, 2.2)); d = V((sin(y) * cos(e), -cos(y) * cos(e), sin(e))); CAM.location = mid + d * D
    q = (-d).to_track_quat("-Z", "Y"); CAM.rotation_euler = q.to_euler(); M = np.array(q.to_matrix())
    if cam.get("box"): x, z, s = cam["box"]; x0, x1, y0, y1 = (x - s / 2) / D, (x + s / 2) / D, (z - 2.2 - s / 2) / D, (z - 2.2 + s / 2) / D
    else:
        P = (points(frames) - np.array(CAM.location)) @ M; u, v = P[:, 0] / -P[:, 2], P[:, 1] / -P[:, 2]; x0, x1, y0, y1 = u.min(), u.max(), v.min(), v.max(); pad = .035 * max(x1 - x0, y1 - y0); x0 -= pad; x1 += pad; y0 -= pad; y1 += pad
        if cam.get("square"): s = max(x1 - x0, y1 - y0) / 2; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; x0, x1, y0, y1 = cx - s, cx + s, cy - s, cy + s
    w, h = x1 - x0, y1 - y0; k = px * SCALE / max(w, h); S.render.resolution_x, S.render.resolution_y = round(w * k), round(h * k)
    CAM.data.lens = 36 / w; CAM.data.shift_x = (x0 + x1) / 2 / w; CAM.data.shift_y = (y0 + y1) / 2 / w

# ---- the ink. The 3D files carry their outline as a shell round every part. The pictures get a cleaner one: a second render
# says which part is where and how far away, and an even line is drawn round the figure and wherever two parts meet.
DETAIL = ("Eye", "Brow", "Mouth", "Tongue", "Puff", "Z ", "Hat line", "Hem line", "Cuff line", "Pocket", "Hood line", "Drawstring", "Finger line", "Folded line", "Knuckle", "Point knuckle")      # drawn on, no outline
DARK = ("Hair", "Sole", "Hat inside", "Hollow")                                                                 # ink already
SOFT = {"Head": 1, "Ear R": 1, "Ear L": 1, "Hat": 2, "Hat brim": 2, "Hood": 3, "Neck": 3}                                           # grown together: a line only where one stands in front of the other
LINE = .11; INK = np.array((0x09, 0x10, 0x22)) / 255
PARTS = [o for o in MESHES if not o.name.startswith(DETAIL)]
for i, o in enumerate(PARTS): o.pass_index = i + 1
DARKS = np.array([False] + [o.name.startswith(DARK) for o in PARTS]); HATS = np.array([False] + [o.name in ("Hat", "Hat brim") for o in PARTS]); SOFTS = np.array([0] + [SOFT.get(o.name, 0) for o in PARTS])
for o in MESHES:
    if "Ink line" in o.modifiers: o.modifiers["Ink line"].show_render = o.name.startswith("Puff")
def id_paint():
    m = bpy.data.materials.new("ID pass"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes.new
    i, c, x, e, o = n("ShaderNodeObjectInfo"), n("ShaderNodeCameraData"), n("ShaderNodeCombineColor"), n("ShaderNodeEmission"), n("ShaderNodeOutputMaterial")
    t.links.new(i.outputs["Object Index"], x.inputs[0]); t.links.new(c.outputs["View Z Depth"], x.inputs[1]); t.links.new(x.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m
IDM = id_paint()
def near(mask, reach):                                       # works only on the part of the picture that matters
    y, x = np.where(mask.any(1))[0], np.where(mask.any(0))[0]; r = int(reach) + 2; a = (slice(max(0, y[0] - r), y[-1] + r + 1), slice(max(0, x[0] - r), x[-1] + r + 1))
    out = np.full(mask.shape, 1e4, np.float32); out[a] = flood(mask[a], reach); return out
def flood(mask, reach):
    """Distance in pixels to the nearest marked pixel (jump flooding; exact enough up to `reach`)."""
    H, W = mask.shape; far = 1e4; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); sx, sy = np.where(mask, xx, -far), np.where(mask, yy, -far); best = np.where(mask, 0, far * far).astype(np.float32); k = 1
    while k * 2 <= reach: k *= 2
    while k >= 1:
        ox, oy, ob = sx, sy, best
        sx, sy, best = sx.copy(), sy.copy(), best.copy()
        for dx in (-k, 0, k):
            for dy in (-k, 0, k):
                if not (dx or dy): continue
                a = (slice(max(0, dy), H + min(0, dy)), slice(max(0, dx), W + min(0, dx))); b = (slice(max(0, -dy), H + min(0, -dy)), slice(max(0, -dx), W + min(0, -dx)))
                qx, qy = ox[b], oy[b]; d = (qx - xx[a]) ** 2 + (qy - yy[a]) ** 2; w = d < best[a]
                best[a] = np.where(w, d, best[a]); sx[a] = np.where(w, qx, sx[a]); sy[a] = np.where(w, qy, sy[a])
        k //= 2
    return np.sqrt(best)
def shot(path):
    R_ = S.render; I = R_.image_settings; W, H = R_.resolution_x, R_.resolution_y; tmp = path + ".id.exr"
    R_.filepath = path; bpy.ops.render.render(write_still=True)
    vl = bpy.context.view_layer; hid = [o for o in MESHES if o.name.startswith(DETAIL) and not o.hide_render]
    for o in hid: o.hide_render = True
    vl.material_override = IDM; n, fs = S.eevee.taa_render_samples, R_.filter_size; S.eevee.taa_render_samples = 1; R_.filter_size = 0; R_.resolution_x, R_.resolution_y = W * 2, H * 2
    I.file_format = "OPEN_EXR"; I.color_depth = "32"; R_.filepath = tmp; bpy.ops.render.render(write_still=True)
    vl.material_override = None; S.eevee.taa_render_samples = n; R_.filter_size = fs; R_.resolution_x, R_.resolution_y = W, H; I.file_format = "PNG"; I.color_depth = "8"
    for o in hid: o.hide_render = False
    i = oiio.ImageInput.open(tmp); g = np.asarray(i.read_image(format="float")).reshape(H * 2, W * 2, -1); i.close(); os.remove(tmp)
    body = g[..., 3] > .5; ids = np.where(body, np.rint(g[..., 0]), 0).astype(int); z = g[..., 1]; px = LINE * (CAM.data.lens / 36 * W * 2) / 26       # line width in fine pixels
    edge = np.zeros_like(body); fine = edge.copy()
    for ax in (0, 1):
        a = [slice(None)] * 2; b = [slice(None)] * 2; a[ax] = slice(0, -1); b[ax] = slice(1, None); a, b = tuple(a), tuple(b); p, q = ids[a], ids[b]; both = (p > 0) & (q > 0); gap = np.abs(z[a] - z[b])
        soft = (SOFTS[p] > 0) & (SOFTS[p] == SOFTS[q]); ok = both & ((~DARKS[p] & ~DARKS[q]) | (DARKS[p] & HATS[q]) | (DARKS[q] & HATS[p])); e = ok & (p != q) & ~soft; edge[a] |= e; edge[b] |= e; e = ok & ~(soft & (SOFTS[p] > 1)) & np.where(p != q, soft & (gap > .07), gap > .25); fine[a] |= e; fine[b] |= e
    w = max(2, int(px * 2.4)); c = np.pad(fine.astype(np.float32), ((w + 1, w), (w + 1, w))).cumsum(0).cumsum(1); k = 2 * w + 1; edge |= fine & (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k] > 2.7 * w)      # a fold must be long enough to deserve a line
    cov = lambda d, r: (lambda c: c.reshape(H, 2, W, 2).mean((1, 3)))(np.clip(r - d + .5, 0, 1))
    far = near(body, px * 1.3); outer = cov(far, px); inner = cov(near(edge, px * .7), px * .5) if edge.any() else np.zeros((H, W)); inner *= cov(far, px * .9)
    a = load(path); al = a[..., 3:]; o = np.maximum(outer, inner)[..., None]; rgb = a[..., :3] * al + INK * (1 - al); rgb = rgb * (1 - inner[..., None]) + INK * inner[..., None]; keep = np.maximum(al, o)
    only = (o < 1 / 255); rgb = np.where(only, a[..., :3], rgb); save(path, np.dstack([rgb, keep]))

def load(p):
    c = oiio.ImageSpec(); c["oiio:UnassociatedAlpha"] = 1; i = oiio.ImageInput.open(p, c); a = i.read_image(format="float"); i.close(); return np.asarray(a).reshape(i.spec().height, i.spec().width, 4)
def save(p, a):
    os.makedirs(os.path.dirname(p), exist_ok=True); s = oiio.ImageSpec(a.shape[1], a.shape[0], 4, "uint8"); s["oiio:UnassociatedAlpha"] = 1; s["png:compressionLevel"] = 9; o = oiio.ImageOutput.create(p); o.open(p, s); o.write_image(np.clip(a, 0, 1).astype(np.float32)); o.close()
def paper_edge(a, r):
    """The twin for dark backgrounds: a thin Paper line round everything."""
    al = a[..., 3]; n = int(r) + 2; big = np.pad(al, n); H, W = al.shape; e = al.copy(); ring = {(round(q * cos(t * np.pi / 24), 2), round(q * sin(t * np.pi / 24), 2)) for t in range(48) for q in ((r, r * .5) if r > 4 else (r,))}
    for x, y in ring:
        i, j = int(np.floor(x)), int(np.floor(y)); u, v = x - i, y - j; g = lambda p, q: big[n + q:n + q + H, n + p:n + p + W]
        e = np.maximum(e, (1 - u) * (1 - v) * g(i, j) + u * (1 - v) * g(i + 1, j) + (1 - u) * v * g(i, j + 1) + u * v * g(i + 1, j + 1))
    rgb = a[..., :3] * al[..., None] + np.array(PAPER) * (1 - al[..., None]); return np.dstack([rgb, e])
def run(*c): subprocess.run([str(x) for x in c], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def pair(a, base):
    save(base + ".png", a); run("cwebp", "-q", 90, "-alpha_q", 100, "-m", 6, "-sharp_yuv", base + ".png", "-o", base + ".webp")

def main():
    only = A.get("only", "").split(",") if A.get("only") else None; names = [n for n in JOBS if not only or n in only or n.split("/")[-1] in only or n.rsplit("/", 1)[0] in only]
    if "part" in A: i, n = map(int, A["part"].split("/")); names.sort(key=lambda j: (JOBS[j][1] is None, "emotions" in j)); names = names[i - 1::n]
    tmp = tempfile.mkdtemp(prefix="nobu-")
    for name in names:
        action, frame, px, cam = JOBS[name]; use(action); base = os.path.join(OUT, name); dark = os.path.join(OUT, "dark", name); T = int(bpy.data.actions[action].frame_range[1]) - 1; r = .009 * px * SCALE
        for d in (base, dark): os.makedirs(os.path.dirname(d), exist_ok=True)
        if frame:
            aim(cam, [frame], px); S.frame_set(frame); shot(tmp + "/a.png"); a = load(tmp + "/a.png"); pair(a, base); pair(paper_edge(a, r), dark)
        else:
            aim(cam, range(1, T + 1, 3), px); fr = list(range(1, T + 1, STEP)); L, K = [], []
            for f in fr:
                S.frame_set(f); p = f"{tmp}/l{f:03}.png"; shot(p); a = load(p); q = f"{tmp}/d{f:03}.png"; save(q, paper_edge(a, r)); L.append(p); K.append(q)
            ms = 1000 * STEP // FPS
            for files, out in ((L, base), (K, dark)): run("img2webp", "-loop", 0, "-lossy", "-q", 72, "-m", 4, "-d", ms, *files, "-o", out + ".webp")
            run("ffmpeg", "-y", "-framerate", FPS / STEP, "-pattern_type", "glob", "-i", tmp + "/l*.png", "-vf", "scale=256:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:reserve_transparent=1:stats_mode=diff[p];[b][p]paletteuse=dither=none:alpha_threshold=128", "-loop", 0, base + ".gif")
            if "keep" in A: shutil.copytree(tmp, os.path.join(A["keep"], name.replace("/", "_")), dirs_exist_ok=True)
            [os.remove(q) for q in L + K]
        print("MADE", name, flush=True)
    shutil.rmtree(tmp)
if __name__ == "__main__" and "--nojobs" not in sys.argv: main()
