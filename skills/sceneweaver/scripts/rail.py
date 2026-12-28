"""Sceneweaver. Render a looping circular railway in world space, with one tracking camera."""

import argparse, subprocess, sys
from pathlib import Path
from PIL import ImageFont, features

ap = argparse.ArgumentParser()
ap.add_argument("output", type=Path)
ap.add_argument("--seconds", type=float, default=18)
ap.add_argument("--width", type=int, default=1080)
ap.add_argument("--sheet", action="store_true")
group = ap.add_mutually_exclusive_group()
group.add_argument("--title", default="")
group.add_argument("--cues", type=Path)
ap.add_argument("--font")
opt = ap.parse_args()
if not (8 <= opt.seconds <= 60 and opt.width % 18 == 0 and 180 <= opt.width <= 2160):
    ap.error("Use 8–60 seconds and even 9:16 dimensions, e.g. width 360, 720 or 1080.")
if opt.output.exists():
    ap.error("Choose a fresh output path")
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
in vec2 uv;out vec4 col;uniform mat3 cam;uniform float t;
void main(){
vec3 d=normalize(cam*vec3(uv*vec2(.36,.64),1.));
float h=d.y;
vec3 a=mix(vec3(1,.83,.59),vec3(1.,.65,.49),smoothstep(-.09,.12,h));
a=mix(a,vec3(.26,.64,.81),smoothstep(.05,.4,h));
a=mix(a,vec3(.07,.35,.72),smoothstep(.35,.8,h));
vec2 p=vec2(atan(d.x,-d.z),asin(d.y))*64.;
float r=fract(sin(dot(floor(p),vec2(53.32,79.14)))*4652.);
a+=smoothstep(.025,.22,h)*step(1.,r)*(.63+.28*sin(t*1.8849556+r*200.))*(1.-smoothstep(.015,.085,length(fract(p)-.5)));
float m=length(d-normalize(vec3(.114,.242,-1.)));
a+=vec3(1.,.68,.38)*(.35*exp(-m*10.)+.24*exp(-m*30.)+1.4*(1.-smoothstep(.048,.050,m)));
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
in vec3 P,N,C;in float e;out vec4 col;uniform vec3 eye,bird;
void main(){
vec3 l=bird-P;float b=length(l);
float k=max(0.,dot(normalize(vec3(.7,1.,.5)),N));
float rim=max(0.,dot(normalize(vec3(.5,.35,-1.)),N));
vec3 a=C*(vec3(.55,.53,.68)+vec3(.64,.54,.42)*k+.08*N.y);
a+=rim*vec3(.48,.25,.21)*(.22+C);
a+=(.12+C)*vec3(1.,.55,.16)*(.13+max(dot(N,normalize(l)),0.))*.25/(.65+b*b);
if(e>0.)a=C*e;else{a*=.974+.065*fract(sin(dot(floor(P*28.),vec3(33.,74.,103.)))*1179.);a=a-.65*max(a-.84,vec3(0));}
float fog=1.-exp(-max(length(eye-P)-9.,0.)*.036);
a=mix(a,vec3(.98,.73,.56),fog*.89);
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


def person(p, g, t, wave):
    side = 1 if g else -1
    p = p @ R(-side * 0.14)
    hair = "311926"
    skin = "e99a6e" if g else "cc794e"
    shirt = "ed4261" if g else "167b83"
    h = 1.95 if g else 2.03

    def b(*a):
        box(p, *a)

    for i in (-1, 1):
        b(i * 0.165, 0.29, 0, 0.264, 0.51, 0.31, "ffc369" if g else "2a3451")
        b(i * 0.165, 0.095, 0.048, 0.293, 0.17, 0.45, "882e4c" if g else "411f29")
        b(i * 0.165, 0.035, 0.048, 0.296, 0.065, 0.46, "f5bc87")
    b(0, (h - 0.09) / 2, 0, 0.61, h - 0.83, 0.436, shirt)
    if g:
        for j in range(4):
            b(0, 0.46 + j * 0.11, 0, 0.83 - 0.06 * j, 0.12, 0.54 - j * 0.026, shirt)
        b(0, 0.451, 0, 0.84, 0.056, 0.55, "ffbd38")
        for x in [-0.22, 0, 0.22]:
            b(x, 0.61, 0.264, 0.045, 0.047, 0.027, "ffdc71")
    else:
        b(0, 1.41, 0.21, 0.205, 0.29, 0.04, "0b525f")
        for j in range(3):
            b(0, 1.21 + j * 0.105, 0.24, 0.04, 0.045, 0.02, "f6b454")
    b(0, h - 0.49, 0, 0.28, 0.29, 0.26, skin)
    up = 0.5 + 0.5 * sin(t * pi * 0.5)
    love = wave
    tilt = (-0.20 * up + 0.14 * (1 - up)) if not g else -0.23 * up - 0.07
    head = (
        p
        @ T(0, h + 0.022 * sin(pi * t + side), 0)
        @ R(side * (0.24 * up - 0.26 * love))
        @ R(tilt, 0)
        @ R(side * (0.06 + 0.14 * love), 2)
    )

    def a(*v):
        box(head, *v)

    a(0, 0, 0, 0.91, 0.806, 0.78, skin)
    a(0, 0.41, -0.03, 1, 0.23, 0.91, hair)
    a(0, 0.01, -0.37, 0.98, 0.8, 0.22, hair)
    a(-0.175, 0.316, 0.4, 0.59, 0.15, 0.094, hair)
    a(-0.334, 0.242, 0.406, 0.248, 0.137, 0.10, hair)
    a(0.344, 0.353, 0.406, 0.255, 0.15, 0.104, hair)
    if not g:
        a(0.08, 0.54, -0.03, 0.74, 0.12, 0.76, hair)
        a(-0.21, 0.59, 0.065, 0.37, 0.09, 0.51, hair)
        a(0, -0.35, 0, 0.932, 0.155, 0.803, "542639")
    else:
        a(0, 0.46, -0.07, 0.8, 0.22, 0.83, hair)
        a(0, 0.136, 0.4, 0.046, 0.047, 0.03, "ec2146")
    for i in [-1, 1]:
        a(i * 0.47, -0.07, 0, 0.118, 0.17, 0.19, skin)
        a(i * 0.446, 0.186, 0.056, 0.09, 0.312, 0.65, hair)
        if g:
            a(i * 0.47, -0.184, 0.06, 0.073, 0.085, 0.099, "ffc737", 1.1)
            a(i * 0.522, 0.28, -0.22, 0.18, 0.19, 0.25, "ff7828")
            a(i * 0.609, 0.18, -0.23, 0.23, 0.33, 0.32, hair)
            a(i * 0.645, 0.04, -0.22, 0.18, 0.22, 0.24, hair)
        else:
            a(i * 0.425, -0.22, 0.355, 0.08, 0.23, 0.083, "542639")
        x = i * 0.207
        a(i * 0.298, -0.138, 0.397, 0.133, 0.054, 0.021, "f47c69" if g else "c96245")
        a(x, 0.155 + 0.04 * up, 0.404, 0.166, 0.031, 0.03, hair)
        if min(abs(t - u) for u in [1.2 + g, 5.4 + g, 11.35 + g, 19.4]) < 0.085 or (
            love > 0.94 and g
        ):
            for k in range(-2, 3):
                a(
                    x + k * 0.034,
                    0.015 - 0.012 * k * k,
                    0.411,
                    0.036,
                    0.036,
                    0.026,
                    hair,
                )
        else:
            a(x, 0.005, 0.402, 0.158, 0.17, 0.032, "fff2df")
            a(
                x - side * 0.018,
                0.008 + up * 0.023,
                0.428,
                0.114,
                0.156,
                0.026,
                "301524",
            )
            a(x - 0.025, 0.047 + up * 0.023, 0.448, 0.041, 0.044, 0.022, "ffffff", 1)
            a(x, 0.09, 0.426, 0.18, 0.029, 0.023, hair)
    a(0, -0.091, 0.42, 0.075, 0.052, 0.061, skin)
    for j in range(-2, 3):
        a(j * 0.041, -0.226 + 0.011 * j * j, 0.417, 0.043, 0.035, 0.023, "762d31")
    for i in [-1, 1]:
        offer = wave if g else 0
        if i == side:
            offer = 0
        arm = (
            p
            @ T(i * 0.376, h - 0.64, 0.31 * offer)
            @ R(i * offer * (2.28 + 0.22 * sin(t * 10)), 2)
            @ R(-offer * 0.36, 0)
        )
        l = 0.39
        box(arm, 0, -l / 2, 0, 0.193, l, 0.238, shirt)
        arm = arm @ T(0, -l, 0) @ R(-0.2 - offer * 0.57, 0)
        box(arm, 0, -l * 0.43, 0, 0.174, l, 0.197, skin)
        box(arm, 0, -0.023, 0, 0.207, 0.093, 0.241, "ffb139" if g else "40b8b0")
        box(arm, 0, -l, 0, 0.18, 0.19, 0.21, skin)
        if i != side:
            returnpoint = arm[:3, 3] + arm[:3, :3] @ V([0, -l, 0]) + [0, 0.228, 0]
    return returnpoint


def smooth(x):
    return min(1, max(0, x)) ** 2 * (3 - 2 * min(1, max(0, x)))


def ring(a, r=17):
    return R(a) @ T(r, 0, 0)


def world():
    B(0, -10, 0, 120, 0.3, 120, "408da5")
    for j in range(240):
        p = ring(2 * pi * j / 240)
        box(p, 0, -0.19, 0, 2.6, 0.26, 0.455, "784353")
        for x in (-0.66, 0.66):
            box(p, x, 0.02, 0, 0.113, 0.13, 0.49, "423044")
        if j % 6 == 0:
            for y, w in [(-0.64, 2.86), (-1.18, 2.28), (-1.75, 1.7), (-5.98, 1.18)]:
                box(p, 0, y, 0, 2.35, 0.64 if y > -2 else 8, w, "cb8560")
    for j in range(60):
        a = 2 * pi * j / 60
        h = rand(6, 22)
        for k in range(12):
            box(
                ring(a, rand(49, 51)),
                0,
                h - k * 2,
                0,
                3 + k * 1.76,
                2.1,
                3 + k * 1.65,
                "fff1d8" if k < 3 else "397587",
            )
    for j in range(143):
        p = ring(rand(0, 6.28), rand(1, 14))
        h = rand(-3, 2)
        box(p, 0, h - 6, 0, 3.3, 11, 3.3, "468573")
        if j % 3:
            box(p, 0, h + 0.6, 0, 0.34, 2.6, 0.34, "713d31")
            for i in range(4):
                w = 1.7 - i * 0.34
                box(
                    p,
                    0,
                    h + i * 0.68,
                    0,
                    w,
                    0.94,
                    w,
                    pick(["107764", "17555c", "339467"]),
                )
        else:
            box(p, 0, h, 0, 2.3, 3, 2.16, pick(["ffc452", "ff8659", "fff0ba"]))
            for i in range(4):
                box(p, 0, h + 1.6 + i * 0.34, 0, 2.66 - i * 0.59, 0.36, 2.55, "b4313d")
            for i in [-0.55, 0.55]:
                box(p, 1.17, h + 0.51, i, 0.06, 0.66, 0.51, "24506a")
    for j in range(46):
        p = ring(j * 2 * pi / 46, rand(38, 45))
        box(p, 0, -4, 0, 11, rand(8, 20), 9, "367670")
    for j in range(62):
        p = ring(rand(0, 2 * pi), rand(33, 55))
        for k in range(4):
            box(p, k * 1.6, rand(9, 10) + j % 8, k, 3.6, 1.35, 5, "fff1da", 1)


world()
base = V(data, "f")


def title_mask(text):
    if not text:
        return []
    fontpath = opt.font or subprocess.check_output(
        [
            "fc-match",
            (
                "Noto Sans Devanagari:style=Bold"
                if any(2304 <= ord(c) < 2432 for c in text)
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


def load_cues(path):
    """Read a visual timing sheet, with exact word onsets when provided."""
    import json

    if not path:
        return []
    rows = json.loads(path.read_text(encoding="utf8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty array of cues")
    end = 0.0
    result = []
    for row in rows:
        start, stop = float(row["start"]), float(row["end"])
        if not end <= start < stop <= opt.seconds or stop - start < 0.28:
            raise ValueError(
                "Use ordered, nonoverlapping cues at least 0.28 seconds long within the reel"
            )
        end = stop
        words = row["text"].split()
        if not words:
            raise ValueError("Provide visible text")
        beats = row.get("onsets", [start] * len(words))
        if (
            len(beats) != len(words)
            or sorted(beats) != beats
            or not all(start <= x < stop - 0.1 for x in beats)
        ):
            raise ValueError(
                "One ordered onset per word, in absolute reel seconds, before the exit"
            )
        pieces = []
        left = 0
        for w, onset in zip(words, beats):
            pts = np.array(title_mask(w), dtype=float)
            if not len(pts):
                raise ValueError("Empty glyph")
            pts[:, 0] += left - pts[:, 0].min()
            left = pts[:, 0].max() + 9
            pieces.append((onset, pts))
        if left > 245:
            raise ValueError("Split this phrase at a word boundary")
        result.append((start, stop, pieces, left - 9))
    return result


cues = load_cues(opt.cues)


def lettering(sec, carriage):
    for start, end, pieces, width in cues:
        if not start <= sec < end:
            continue
        # Gold inlay along the carriage roof. Frame this side in the cue window.
        pose = carriage @ T(1.245, 3.897, 0) @ R(pi / 2)
        unit = min(3.98 / (width + 1), 0.016)
        box(pose, 0, 0, -0.038, 4.46, 0.54, 0.063, "234452")
        for height in (-0.261, 0.261):
            box(pose, 0, height, 0, 4.46, 0.022, 0.03, "ffc770", 1)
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
                Y = y * unit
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
                    "ffd154" if index % 2 else "fff2d2",
                    1.01,
                )


mask = title_mask(opt.title)


def sign(p, phase):
    size = 5.1 / (1 + max([abs(x) * 2 for x, y in mask] or [1]))
    for j, (x, y) in enumerate(mask):
        u = smooth(phase * 4 - 0.7 * x * size / 4.7) - smooth((phase - 0.78) * 6)
        if u <= 0.04:
            continue
        box(
            p,
            x * size,
            y * size + (1 - u) * sin(j) * 2,
            0,
            size * 0.98 * u,
            size * 0.98 * u,
            0.13,
            "ffcd41" if x < 0 else "fffbe1",
            1.0,
        )
        box(
            p,
            x * size,
            y * size + (1 - u) * sin(j) * 2 - 0.058,
            -0.079,
            size * 1.16 * u,
            size * 1.16 * u,
            0.17,
            "68253b",
        )


def train(a, t):
    brass = "ffbc48"
    teal = "006779"
    red = "cf3834"
    navy = "152842"
    cream = "fff1be"
    for j in range(-2, 2):
        p = ring(a + j * 0.274)

        def b(*v):
            box(p, *v)

        b(0, 0.66, 0, 2.32, 0.37, 4.51, red)
        b(0, 0.86, 0, 2.34, 0.12, 4.51, brass)
        for side in [-1, 1]:
            for z in [-1.39, 1.39]:
                hub = p @ T(0.84 * side, 0.42, z) @ R(-t * 4 * pi, 0)
                for k in range(4):
                    box(hub @ R(k * pi / 4, 0), 0, 0, 0, 0.42, 0.74, 0.32, navy)
                box(hub, 0.22 * side, 0, 0, 0.09, 0.54, 0.54, red)
                box(hub, 0.28 * side, 0, 0, 0.1, 0.21, 0.21, brass)
        if j != 1:
            b(0, 1.34, 0, 2.18, 0.9, 4.4, teal)
            b(0, 1.82, 0, 2.24, 0.12, 4.43, brass)
            b(0, 3.88, 0, 2.46, 0.19, 4.56, red)
            b(0, 4.06, 0, 1.91, 0.2, 4.44, red)
            for z in [-2.11, -0.03, 2.11]:
                for x in [-1, 1]:
                    b(x, 2.73, z, 0.18, 2.08, 0.14, cream)
            b(-1.03, 2.72, 0, 0.08, 1.79, 4.28, "302344")
            for z in [-1.5, -0.6, 0.6, 1.5]:
                b(1.11, 1.36, z, 0.04, 0.16, 0.17, brass)
            if j == 0:
                wave = (smooth((t - 1) / 1.4) - smooth((t - 4) / 1.2)) + (
                    smooth((t - 16) / 1.5) - smooth((t - 19) / 0.7)
                )
                for g in [True, False]:
                    person(p @ T(0.55, 0.987, -1 if g else 1) @ R(pi / 2), g, t, wave)
                for k in range(21):
                    b(
                        1.15 + 0.07 * sin(k * 0.5 + t * pi),
                        2.42 + 0.14 * sin(k * 0.48 - pi * t),
                        -1 + k * 0.188,
                        0.085,
                        0.18,
                        0.22,
                        "ff385e" if k < 20 else brass,
                    )
            else:
                for z in [-1, 1]:
                    b(0.44, 2.39, z, 0.69, 1, 0.7, pick_seat(j, z))
                    b(0.44, 2.94, z, 0.67, 0.58, 0.67, "e69b6b")
                    b(0.44, 3.22, z, 0.71, 0.24, 0.71, navy)
        else:
            b(0, 1.68, -0.53, 1.65, 1.57, 3.35, teal)
            for z in [-2.13, -0.9, 0.25]:
                b(0, 1.68, z, 1.74, 1.66, 0.12, brass)
            b(0, 1.68, -2.24, 1.38, 1.32, 0.14, navy)
            b(0, 1.68, -2.36, 0.92, 0.92, 0.19, red)
            b(0, 1.68, -2.52, 0.51, 0.51, 0.18, "ffdf74", 1.3)
            b(0, 2.86, -1.51, 0.57, 1.02, 0.57, navy)
            b(0, 3.28, -1.51, 0.78, 0.22, 0.78, brass)
            b(0, 3.48, -1.51, 0.96, 0.24, 0.96, navy)
            b(0, 1.71, 1.51, 2.03, 1.7, 1.45, red)
            b(0, 3.86, 1.51, 2.45, 0.22, 1.78, navy)
            for x in [-0.93, 0.93]:
                for z in [0.88, 2.11]:
                    b(x, 3.12, z, 0.14, 1.36, 0.14, brass)
            for k in range(24):
                u = (t * 0.6 + k / 24) % 1
                d = 0.21 + 0.59 * u
                box(
                    p
                    @ T(0.23 * sin(k * 4) * u, 3.58 + 4 * u, -1.51 + 5 * u * u)
                    @ R(k + t * pi, 2),
                    0,
                    0,
                    0,
                    d,
                    d,
                    d,
                    "ebddcb",
                    1.0,
                )


def pick_seat(j, z):
    return "ef8251" if j * z > 0 else "259eac"


def render(u):
    global data
    data = []
    t = u * 20
    a = -2 * pi * u
    train(a, t)
    p = ring(a)
    # Catmull-Rom tracking camera in the moving carriage's coordinates
    keys = V(
        [
            [4.04, 2.83, -1.39, 1, 2.74, -1],
            [5.38, 2.64, -0.12, 1, 2.55, -0.2],
            [9.5, 4.7, 2.2, 0, 2.75, -1],
            [9.5, 9, -5, 0, 2, -4],
            [3.1, 4, -12, 0, 2, -5.1],
            [7.6, 1.61, -9.5, 0, 2, -4.8],
            [11, 3.6, -2.1, 0, 3.92, -1],
            [10, 4.5, 1, 0, 4.03, -0.5],
            [6.32, 3.3, 1.76, 1, 2.42, 0.6],
            [5.1, 2.7, -0.13, 1, 2.72, -0.4],
        ]
    )
    i = int(t / 2) % 10
    s = (t / 2) % 1
    A, B, C, D = keys[[(i - 1) % 10, i, (i + 1) % 10, (i + 2) % 10]]
    m = 0.5 * (
        (2 * B)
        + (-A + C) * s
        + (2 * A - 5 * B + 4 * C - D) * s * s
        + (-A + 3 * B - 3 * C + D) * s**3
    )
    for start, end, _, _ in cues:
        weight = smooth((u * opt.seconds - start + 0.42) / 0.42) * smooth(
            (end + 0.42 - u * opt.seconds) / 0.42
        )
        m = m * (1 - weight) + weight * V([8.7, 3.8, 0.41 * sin(t), 0, 3.17, 0])
    eye, aim, bird = [(p @ V([*v, 1]))[:3] for v in [m[:3], m[3:], [2.3, 3.4, -1.4]]]
    if 10.25 < t < 15.75:
        sign(p @ T(0, 5.92, -0.86) @ R(pi / 2), (t - 10.5) / 5.15)
    for j in range(115):
        v = (t * 0.35 + j * 0.618) % 1
        box(
            p
            @ T(
                1.64 + 1.16 * sin(j * 12.74),
                3.56 + 1.7 * sin(j * 8.46 + t * pi) - v,
                -11 + 17 * v,
            )
            @ R(t * pi + j, 2),
            0,
            0,
            0,
            0.098,
            0.047,
            0.082,
            "ff7497" if j % 3 else "ffe57c",
            1,
        )
    z = norm(aim - eye)
    x = norm(np.cross(z, [0, 1, 0]))
    y = np.cross(x, z)
    cam = V([x, y, z])
    lettering(u * opt.seconds, p)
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
    arr = np.vstack((base, V(data, "f")))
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


if opt.sheet:
    tiles = [render(k / 12) for k in range(12)]
    if not cv2.imwrite(
        str(opt.output),
        np.vstack([np.hstack(tiles[j : j + 6]) for j in [0, 6]])[:, :, ::-1],
    ):
        raise IOError(opt.output)
else:
    n = round(opt.seconds * 24)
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
            "24",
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
            process.stdin.write(render(k / n).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("Encoding failed")
