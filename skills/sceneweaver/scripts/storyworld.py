"""Sceneweaver Storyworld. Render a numbered board or a silent film from the same shot list."""

import argparse, json, subprocess, sys
from pathlib import Path
from PIL import ImageFont, features, Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("plan", type=Path)
ap.add_argument("output", type=Path)
ap.add_argument("--width", type=int, default=1080)
ap.add_argument("--sheet", action="store_true")
ap.add_argument("--font")
opt = ap.parse_args()
shots = json.loads(opt.plan.read_text(encoding="utf8"))
if opt.output.exists() or opt.width % 18 or not 180 <= opt.width <= 2160 or not shots:
    ap.error("Choose a fresh output, nonempty plan and width 180–2160 divisible by 18")
start = 0
for i, s in enumerate(shots, 1):
    s["start"] = start
    if len(s.get("faces", ["hope", "smile"])) != 2 or any(
        m not in ("smile", "neutral", "sad", "hope") for m in s.get("faces", [])
    ):
        ap.error("Supply two expressions")
    if (
        not start + 0.5 <= s["end"] <= 600
        or s["world"] not in ("city", "sky")
        or s["shot"] not in ("left", "right", "pair", "wide")
        or s["action"] not in ("wait", "offer", "catch", "release")
        or s.get("in", "cut") not in ("cut", "up", "left", "right", "down")
    ):
        ap.error(f"Check scene {i}, including cumulative end time")
    start = s["end"]
opt.seconds = start
import moderngl as gl, numpy as np, cv2, random
from math import *
from functools import lru_cache

cv2.setNumThreads(2)
W = opt.width
H = W * 16 // 9
# Linux renders without a display through EGL. macOS and Windows have no EGL, so they use the native context.
c = gl.create_standalone_context(**({"backend": "egl"} if sys.platform == "linux" else {}))
f = c.simple_framebuffer((W, H), components=3)
f.use()
sky = c.program(
    vertex_shader="""#version 330
out vec2 uv;
void main(){uv=vec2(gl_VertexID==1?3:-1,gl_VertexID==2?3:-1);gl_Position=vec4(uv,1,1);}""",
    fragment_shader="""#version 330
in vec2 uv;out vec4 col;uniform mat3 cam;uniform float t;uniform vec3 top,horizon;
void main(){
vec3 d=normalize(cam*vec3(uv*vec2(.36,.64),1.));
float h=d.y;
vec3 a=mix(horizon,top,smoothstep(-.15,.58,h));
vec2 p=vec2(atan(d.x,-d.z),asin(d.y))*36.;
float r=fract(sin(dot(floor(p),vec2(53.32,79.14)))*4652.);
a+=step(.94,r)*(.63+.28*sin(t*2.+r*200.))*(1.-smoothstep(.018,.087,length(fract(p)-.5)));
col=vec4(a,1);}
""",
)
sv = c.vertex_array(sky, [])
prog = c.program(
    vertex_shader="""#version 330
in vec3 v,n,base;in mat4 M;in float lit;
uniform mat4 vp;out vec3 N,P,C;out float e;
void main(){vec4 p=M*vec4(v,1.);P=p.xyz;N=normalize(mat3(M)*n);C=base;e=lit;gl_Position=vp*p;}""",
    fragment_shader="""#version 330
in vec3 P,N,C;in float e;out vec4 col;uniform vec3 eye,bird,tint,haze;
void main(){
vec3 l=bird-P;float b=length(l);
float k=max(0.,dot(normalize(vec3(.7,1.,.5)),N));
float rim=max(0.,dot(normalize(vec3(.5,.35,-1.)),N));
vec3 a=tint*C*(vec3(.55,.53,.68)+vec3(.64,.54,.42)*k+.08*N.y);
a+=rim*vec3(.48,.25,.21)*(.22+C);
a+=(.12+C)*vec3(1.,.55,.16)*(.13+max(dot(N,normalize(l)),0.))*.68/(.65+b*b);
if(e>0.)a=C*e;else{a*=.974+.065*fract(sin(dot(floor(P*28.),vec3(33.,74.,103.)))*1179.);a=a-.65*max(a-.84,vec3(0));}
float fog=1.-exp(-max(length(eye-P)-9.,0.)*.036);
a=mix(a,haze,fog*.89);
col=vec4(a,1.);}
""",
)
V = np.array
I = np.eye(4)
verts = []
for j in range(3):
    for sign in (-1, 1):
        for u, v in [(0, 0), (0, 1), (1, 1), (0, 0), (1, 1), (1, 0)]:
            verts.append(
                np.r_[
                    np.roll([0.5 * sign, u - 0.5, v - 0.5], j), np.roll([sign, 0, 0], j)
                ]
            )
buf = c.buffer(reserve=2000000)
vao = c.vertex_array(
    prog,
    [
        (c.buffer(V(verts, "f")), "3f 3f", "v", "n"),
        (buf, "16f 3f 1f/i", "M", "base", "lit"),
    ],
)


def T(x=0, y=0, z=0):
    m = I.copy()
    m[:3, 3] = (x, y, z)
    return m


def R(a, j=1):
    m = I.copy()
    u = (j + 1) % 3
    v = (j + 2) % 3
    m[u, u] = m[v, v] = cos(a)
    m[u, v] = -sin(a)
    m[v, u] = sin(a)
    return m


@lru_cache(None)
def color(q):
    return [int(q[j : j + 2], 16) / 255 for j in (0, 2, 4)]


data = []


def box(p, x, y, z, w, h, d, q, e=0):
    m = p @ T(x, y, z)
    m[:3, :3] *= [w, h, d]
    data.append(m.T.flatten().tolist() + color(q) + [e])


def B(*args):
    box(I, *args)


random.seed(24)
rand = random.uniform
pick = random.choice


def norm(x):
    return x / np.linalg.norm(x)


def smooth(x):
    return min(1, max(0, x)) ** 2 * (3 - 2 * min(1, max(0, x)))


def title_mask(text):
    if not text:
        return []
    fontpath = opt.font or subprocess.check_output(
        [
            "fc-match",
            (
                "Noto Sans Devanagari:style=Bold"
                if any(2304 <= ord(ch) < 2432 for ch in text)
                else "DejaVu Sans:style=Bold"
            ),
            "-f",
            "%{file}",
        ],
        text=True,
    )
    if any(2304 <= ord(ch) < 2432 for ch in text) and not features.check("raqm"):
        raise RuntimeError("Pillow needs RAQM for Devanagari")
    font = ImageFont.truetype(fontpath, 29)
    im = font.getmask(text, mode="L")
    w, h = im.size
    if w > 245:
        raise ValueError("Shorten the sign or split into two reveals")
    return [
        (x - w / 2, h / 2 - y) for y, x in np.argwhere(np.array(im).reshape(h, w) > 95)
    ]


for s in shots:
    lines = s.get("text", "").splitlines()
    words = s.get("text", "").split()
    beats = s.get("onsets", [s["start"]] * len(words))
    if (
        len(lines) > 2
        or len(beats) != len(words)
        or sorted(beats) != beats
        or any(not s["start"] <= a < s["end"] - 0.24 for a in beats)
    ):
        ap.error("Use up to two lines and ordered absolute onsets with time to settle")
    s["rows"] = []
    j = 0
    for row in lines:
        pieces = []
        left = 0
        for word in row.split():
            pts = V(title_mask(word), dtype=float)
            if not len(pts):
                raise ValueError("Check font")
            pts[:, 0] += left - pts[:, 0].min()
            left = pts[:, 0].max() + 9
            pieces.append((beats[j], pts))
            j += 1
        if not pieces or left > 254:
            raise ValueError("Split the line at a word boundary")
        s["rows"].append((pieces, left - 9))


def lettering(s, sec):
    start, end = s["start"], s["end"]
    if not s["rows"]:
        return
    focus = {"left": -0.85, "right": 0.85}.get(s["shot"], 0)
    span = {"left": 1.96, "right": 1.96, "pair": 3.68, "wide": 4.65}[s["shot"]]
    height = {"left": 4.04, "right": 4.04, "pair": 4.91, "wide": 5.31}[s["shot"]]

    def sag(x):
        return 0.37 * (x / span) ** 2 + 0.045 * sin(sec * 2 + x)

    for k in range(-33, 34):
        x = k * span / 60
        B(focus + x, height + sag(x), -0.74, span / 59, 0.023, 0.03, "fdac49", 1)
        if k % 6 == 0:
            B(
                focus + x,
                height + sag(x) - 0.046,
                -0.74,
                0.052,
                0.093,
                0.05,
                "fff7be",
                1.24,
            )
    for row, (pieces, width) in enumerate(s["rows"]):
        unit = min(0.88 * span / (width + 1), span * 0.0062)
        pose = T(focus, height - (0.13 + 0.203 * row) * span, -0.74)
        for index, (onset, points) in enumerate(pieces):
            if sec < onset:
                continue
            rise = smooth((sec - onset) / min(0.155, (end - onset) * 0.32))
            exit = smooth((sec - end + 0.12) / 0.12)
            for j, (x, y) in enumerate(points):
                k = rise * (1 - exit)
                if k < 0.025:
                    continue
                X = (x - width * 0.5) * unit
                Y = y * unit + sag(X) - (1 - k) * unit * 6
                Z = 0
                box(
                    pose,
                    X,
                    Y - 1.18 * unit,
                    Z - 1.7 * unit,
                    unit * 1.56 * k,
                    unit * 1.56 * k,
                    unit * 3.4,
                    "39152a",
                    0.87,
                )
                box(
                    pose,
                    X,
                    Y,
                    Z,
                    unit * 0.994 * k,
                    unit * 0.994 * k,
                    unit * 1.38,
                    (
                        s.get("accent", "ffce56")
                        if index + sum(len(p) for p, w in s["rows"][:row])
                        == s.get("focus", -1)
                        else s.get("ink", "fff7ee")
                    ),
                    1.01,
                )


# World geometry is deterministic even when frames are sampled out of order.
def setbuild(world, t):
    random.seed(127)
    if world == "city":
        for i in range(-8, 9):
            x = i * 1.8
            y = rand(1, 6)
            z = rand(-12, -6)
            B(x, y - 6, z, 1.72, 12, 2, pick(["614785", "4566a2", "383564", "af5282"]))
            B(x, y, z, 1.8, 0.09, 2.1, "ffa17b", 1)
            for j in range(9):
                for k in (-0.5, 0, 0.5):
                    if rand(0, 1) < 0.55:
                        B(
                            x + k,
                            y - 0.4 - j * 0.56,
                            z + 1,
                            0.27,
                            0.31,
                            0.08,
                            pick(["ffbb65", "fea095", "93eaf9"]),
                            1,
                        )
        B(0, -0.21, 0, 9, 0.42, 6, "8575aa")
        for i in range(-7, 8):
            B(i * 0.6, 0.48, -2.7, 0.055, 0.96, 0.055, "51496f")
            B(i * 0.6, 0.01, 0, 0.02, 0.01, 6, "534872")
        B(0, 0.94, -2.7, 9, 0.08, 0.11, "ffa474")
    else:
        for i in range(24):
            x, z = rand(-12, 12), rand(-13, -4)
            y = rand(-2, 4)
            for j in range(8):
                B(
                    x + rand(-1.6, 1.6) + 0.3 * sin(t * 0.5),
                    y + rand(-0.36, 0.36),
                    z + rand(-1, 1),
                    1,
                    0.78,
                    1,
                    pick(["ffcaef", "ffe9dc", "dbc2ff"]),
                )
        for i in range(-6, 7):
            for j in range(-4, 5):
                r = hypot(i, j)
                if r < 6:
                    B(
                        i * 0.55,
                        -0.46 - max(0, r - 3) * rand(0.1, 0.5),
                        j * 0.55,
                        0.55,
                        0.92,
                        0.55,
                        pick(["ffe6fb", "f9cbe9", "eeccff"]),
                    )
    for i in range(42):
        x, y, z = rand(-5, 5), rand(0.1, 7), rand(-4, -0.8)
        B(x, y + 0.14 * sin(t + i), z, 0.036, 0.036, 0.036, "fff6ac", 1.3)


def player(side, t, u, action, mood, hidden):
    x = side * (1.85 if hidden else 0.91)
    hair, coat, skin = (
        ("322136", "ff6855", "cf805d") if side < 0 else ("52263d", "16c7be", "ffc185")
    )
    for j in range(4):
        B(x, 0.012 + j * 0.002, 0, 1.06 - j * 0.13, 0.008, 0.58 - j * 0.07, "674f86")
    p = T(x, 0, 0) @ R(-side * 0.31)
    for sign in (-1, 1):
        box(p, sign * 0.19, 0.39, 0, 0.32, 0.71, 0.38, "383360")
        box(p, sign * 0.19, 0.105, 0.065, 0.35, 0.21, 0.53, "fff0cb")
    reach = smooth(u * 2.1)
    lift = {
        "wait": 0.14 + 0.12 * sin(t * 3),
        "offer": 1.74 * reach,
        "catch": 1.73 - 0.32 * reach,
        "release": 1.42 + 1.12 * reach,
    }[action]
    torso = p @ T(0, 0.72, 0) @ R(-side * 0.05 * sin(t * 2), 2)
    box(torso, 0, 0.42, 0, 0.79, 0.88, 0.48, coat)
    box(torso, 0, 0.72, 0, 0.84, 0.14, 0.53, "ffe292")
    for sign in (-1, 1):
        a = lift if sign == -side else 0.14 + 0.12 * sin(t * 3)
        arm = torso @ T(sign * 0.49, 0.7, 0) @ R(sign * a * 0.68, 2) @ R(-a * 0.66, 0)
        box(arm, 0, -0.19, 0, 0.255, 0.42, 0.29, coat)
        wrist = arm @ T(0, -0.37, 0) @ R(-0.25, 0)
        box(wrist, 0, -0.14, 0, 0.23, 0.31, 0.25, coat)
        box(wrist, 0, -0.35, 0, 0.23, 0.21, 0.245, skin)
        if sign == -side:
            palm = (wrist @ T(0, -0.36, 0.23))[:3, 3]
    happy = mood == "smile" or (mood == "hope" and u > 0.48)
    sad = mood == "sad" or (mood == "hope" and not happy)
    h = (
        torso
        @ T(0, 1.43, 0)
        @ R(0.1 * sin(t * 2), 1)
        @ R(0.11 if sad else -0.075 - 0.12 * reach * (action == "release"), 0)
        @ R(side * 0.08 * cos(t * 2), 2)
    )
    box(h, 0, 0, 0, 1.15, 1.11, 0.96, skin)
    box(h, 0, 0.52, 0, 1.27, 0.31, 1.05, hair)
    box(h, 0, -0.08, -0.42, 1.21, 1.1 if side < 0 else 1.59, 0.36, hair)
    for j in range(5):
        box(
            h,
            (j - 2) * 0.23,
            0.37 - 0.047 * ((j + side) % 3),
            0.485,
            0.236,
            0.22,
            0.106,
            hair,
        )
    if side > 0:
        box(h, 0.43, 0.71, -0.21, 0.47, 0.43, 0.51, hair)
    else:
        box(h, 0, 0.604, 0, 1.32, 0.17, 1.12, "ffb945")
    for sign in (-1, 1):
        box(h, sign * 0.56, 0.06, 0, 0.13, 0.73, 0.986, hair)
        box(h, sign * 0.36, -0.23, 0.49, 0.195, 0.074, 0.025, "f57272")
        brow = h @ T(sign * 0.24, 0.137, 0.5) @ R(sign * (-0.32 if sad else 0.08), 2)
        box(brow, 0, 0, 0, 0.235, 0.046, 0.04, hair)
        if (t + side * 0.53) % 2.78 < 0.13:
            box(h, sign * 0.24, -0.084, 0.509, 0.19, 0.043, 0.043, hair)
        else:
            box(h, sign * 0.24, -0.07, 0.49, 0.185, 0.218, 0.038, "fffbf4", 1)
            box(
                h,
                sign * 0.24 - side * 0.029,
                -0.063,
                0.52,
                0.126,
                0.206,
                0.035,
                "281b32",
            )
            box(
                h,
                sign * 0.24 - side * 0.029,
                0.0,
                0.544,
                0.052,
                0.05,
                0.015,
                "ffffff",
                1,
            )
        if sad and sign == side:
            box(h, sign * 0.24, -0.18 - 0.16 * u, 0.52, 0.059, 0.11, 0.034, "88dcff", 1)
        box(
            h,
            sign * 0.115,
            -0.344 + (0.045 if happy else -0.045 if sad else 0),
            0.508,
            0.065,
            0.074,
            0.04,
            "642538",
        )
    box(h, 0, -0.344, 0.51, 0.194, 0.064, 0.04, "642538")
    return palm


def sample(t):
    global data
    data = []
    i = next(j for j, q in enumerate(shots) if t < q["end"])
    s = shots[i]
    u = (t - s["start"]) / (s["end"] - s["start"])
    world = s["world"]
    setbuild(world, t)
    top, horizon, tint = s.get(
        "light",
        (
            ["262059", "ffa47d", "ebdcff"]
            if world == "city"
            else ["7036af", "ffabd1", "fff3ea"]
        ),
    )
    sky["top"].value = color(top)
    sky["horizon"].value = prog["haze"].value = color(horizon)
    prog["tint"].value = color(tint)
    action = s["action"]
    a, b = [
        player(side, t, u, action, mood, s["shot"] == ("left" if side > 0 else "right"))
        for side, mood in zip((-1, 1), s.get("faces", ["hope", "smile"]))
    ]
    bird = {
        "wait": a,
        "offer": a
        + (b - a) * smooth((u - 0.44) * 2)
        + V([0, 0.27 * sin(pi * smooth((u - 0.44) * 2)), 0]),
        "catch": b,
        "release": b + V([0, 4.6, -1]) * smooth((u - 0.38) * 1.9),
    }[action]
    p = T(*bird) @ R(t * 2)
    for j in range(-2, 3):
        box(p, 0, j * 0.072, 0, 0.076 * (5 - 2 * abs(j)), 0.076, 0.14, "ffbc35", 1.25)
    box(p, 0, 0, 0, 0.16, 0.16, 0.16, "fffac1", 1.5)
    x, y, d = {
        "left": (-0.83, 2.41, 3.03),
        "right": (0.83, 2.41, 3.03),
        "pair": (0, 1.93, 6.35),
        "wide": (0, 2.38, 8.4),
    }[s["shot"]]
    aim = V([x, y, 0.0])
    angle = s.get("orbit", 0.24) * (smooth(u) - 0.5)
    d *= 1 + s.get("push", 0.11) * (0.5 - smooth(u))
    eye = aim + V([d * sin(angle), 0.43, d * cos(angle)])
    for direction, m in [
        (s.get("in", "cut"), -smooth(1 - (t - s["start"]) / 0.26)),
        (
            shots[i + 1].get("in", "cut") if i + 1 < len(shots) else "cut",
            smooth(1 - (s["end"] - t) / 0.26),
        ),
    ]:
        dx, dy = {
            "cut": (0, 0),
            "up": (0, 1),
            "down": (0, -1),
            "left": (-1, 0),
            "right": (1, 0),
        }[direction]
        aim += V([dx, dy, 0]) * m * d * 0.77
    z = norm(aim - eye)
    x = norm(np.cross(z, [0, 1, 0]))
    y = np.cross(x, z)
    cam = V([x, y, z])
    lettering(s, t)
    sky["cam"].write(cam.astype("f"))
    sky["t"].value = t
    f.clear()
    c.disable(gl.DEPTH_TEST)
    sv.render(vertices=3)
    c.enable(gl.DEPTH_TEST)
    view = I.copy()
    view[:3, :3] = cam
    view[:3, 3] = -cam @ eye
    proj = V(
        [[1 / 0.36, 0, 0, 0], [0, 1 / 0.64, 0, 0], [0, 0, 1.002, -0.2], [0, 0, 1, 0]]
    )
    prog["vp"].write((proj @ view).T.astype("f").tobytes())
    prog["eye"].value = tuple(eye)
    prog["bird"].value = tuple(bird)
    arr = V(data, "f")
    buf.write(arr)
    vao.render(instances=len(arr))
    im = np.frombuffer(f.read(components=3), np.uint8).reshape(H, W, 3)[::-1].copy()
    small = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    m = cv2.subtract(small[:, :, 0], 184)
    glow = cv2.merge(
        [m, cv2.convertScaleAbs(m, alpha=0.64), cv2.convertScaleAbs(m, alpha=0.29)]
    )
    for s in (2, 8):
        im = cv2.addWeighted(
            im, 1, cv2.resize(cv2.GaussianBlur(glow, (0, 0), s), (W, H)), 0.32, 0
        )
    return im


def render(t):
    # A short shutter during the pan keeps the held shots crisp.
    if any(s.get("in", "cut") != "cut" and abs(s["start"] - t) < 0.26 for s in shots):
        return np.mean(
            [
                sample(max(0, min(opt.seconds - 0.0001, t + dt)))
                for dt in (-0.012, -0.006, 0, 0.006, 0.012)
            ],
            axis=0,
        ).astype(np.uint8)
    return sample(t)


if opt.sheet:
    cols = min(3, len(shots))
    board = Image.new(
        "RGB", (cols * W, ceil(len(shots) / cols) * (H + W // 4)), "#211c37"
    )
    draw = ImageDraw.Draw(board)
    font = ImageFont.truetype(
        subprocess.check_output(
            ["fc-match", "DejaVu Sans", "-f", "%{file}"], text=True
        ),
        W // 18,
    )
    for i, s in enumerate(shots):
        x = i % cols * W
        y = i // cols * (H + W // 4)
        sec = max(
            s["start"] + 0.65 * (s["end"] - s["start"]),
            max(s.get("onsets") or [s["start"]]) + 0.16,
        )
        board.paste(Image.fromarray(render(sec)), (x, y))
        draw.text(
            (x + 6, y + H + 3),
            f'{i+1:02}   {s["start"]:g}–{s["end"]:g}s\n{s["world"]}  /  {s["shot"]}  /  {s["action"]}',
            font=font,
        )
    board.save(opt.output)
else:
    n = round(opt.seconds * 30)
    with subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-n",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{W}x{H}",
            "-r",
            "30",
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(opt.output),
        ],
        stdin=subprocess.PIPE,
    ) as process:
        for k in range(n):
            process.stdin.write(render(k / 30).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("Encoding failed")
