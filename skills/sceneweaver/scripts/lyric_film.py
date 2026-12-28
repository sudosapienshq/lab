"""Sceneweaver Storyworld. Render a numbered board or a silent film from the same shot list."""

import acting
from acting import keys
import argparse, json, subprocess, sys
from pathlib import Path
from PIL import ImageFont, features, Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("plan", type=Path)
ap.add_argument("output", type=Path)
ap.add_argument("--width", type=int, default=1080)
ap.add_argument("--sheet", action="store_true")
ap.add_argument("--font")
ap.add_argument("--fps", type=int, choices=(30, 60), default=60)
opt = ap.parse_args()
shots = json.loads(opt.plan.read_text(encoding="utf8"))
if opt.output.exists() or opt.width % 18 or not 180 <= opt.width <= 2160 or not shots:
    ap.error("Choose a fresh output, nonempty plan and width 180–2160 divisible by 18")
# Choose an action for the meaning of each line. Order and duration are editable.
SCENES = "lantern prayer blossom doorway anklets lotus garden laughter flute bridge embrace clock".split()
start = 0.0
for n, shot in enumerate(shots, 1):
    shot["start"] = start
    if shot.get("scene") not in SCENES or not shot.get("meaning", "").strip():
        ap.error(f"Shot {n} needs a scene and its emotional meaning")
    if not start + 0.65 <= shot["end"] <= 600 or shot.get("in", "cut") not in (
        "cut",
        "up",
        "down",
        "left",
        "right",
    ):
        ap.error(f"Check transition and cumulative end of shot {n}")
    lines = shot.get("text", "").splitlines()
    words = shot.get("text", "").split()
    if len(lines) > 2 or any(not line.strip() for line in lines):
        ap.error("Use up to two nonempty lines")
    beats = shot.setdefault("onsets", [start] * len(words))
    if (
        len(beats) != len(words)
        or sorted(beats) != beats
        or any(not start <= b < shot["end"] - 0.26 for b in beats)
    ):
        ap.error(f"Shot {n} needs ordered absolute word times with a readable hold")
    start = shot["end"]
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
vec3 a=mix(horizon,top,smoothstep(-.27,.46,h));
vec2 p=vec2(atan(d.x,-d.z),asin(d.y))*36.;
float r=fract(sin(dot(floor(p),vec2(53.32,79.14)))*4652.);
a+=step(.94,r)*(.63+.28*sin(t*2.+r*200.))*(1.-smoothstep(.018,.087,length(fract(p)-.5)));
float moon=length(d-normalize(vec3(-.05,.225,-1.)));
a+=vec3(1.,.64,.24)*(.5*exp(-moon*8.)+1.35*(1.-smoothstep(.084,.085,moon)));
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
in vec3 P,N,C;in float e;out vec4 col;uniform vec3 eye,bird,tint,haze;uniform sampler2DShadow shade;uniform mat4 lightmat;
void main(){
vec3 l=bird-P;float b=length(l);
float k=max(0.,dot(normalize(vec3(.7,1.,.5)),N));
float rim=max(0.,dot(normalize(vec3(.5,.35,-1.)),N));
vec3 a=tint*C*(vec3(.64,.58,.63)+vec3(.48,.51,.41)*k+.08*N.y);
a+=rim*vec3(.48,.25,.21)*(.22+C);
a+=(.12+C)*vec3(1.,.55,.16)*(.13+max(dot(N,normalize(l)),0.))*.31/(.65+b*b);
if(e>0.)a=C*e;else{a*=.988+.031*fract(sin(dot(floor(P*28.),vec3(33.,74.,103.)))*1179.);a=a-.50*max(a-.86,vec3(0));
vec3 p=(lightmat*vec4(P+N*.016,1.)).xyz*.5+.5;
if(all(lessThan(abs(p.xy-.5),vec2(.498)))){
float v=0.;
for (int j=0;j<6;j++){float a=float(j)*2.4;v+=texture(shade,p+vec3(.0012*sqrt(float(j))*vec2(cos(a),sin(a)),-.00055));}
a*=mix(vec3(.77,.78,.9),vec3(1.03,1.024,1.),v/6.);
}}
float fog=1.-exp(-max(length(eye-P)-9.,0.)*.073);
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
buf = c.buffer(reserve=8000000)
vao = c.vertex_array(
    prog,
    [
        (c.buffer(V(verts, "f")), "3f 3f", "v", "n"),
        (buf, "16f 3f 1f/i", "M", "base", "lit"),
    ],
)


shadow = c.depth_texture((1024, 1024))
shadow.compare_func = "<="
shadow.repeat_x = shadow.repeat_y = False
sf = c.framebuffer(depth_attachment=shadow)
depthpr = c.program(
    vertex_shader="""#version 330
in vec3 v; in mat4 M; uniform mat4 lightmat;
void main(){gl_Position=lightmat*M*vec4(v,1.);}
""",
    fragment_shader="""#version 330
void main(){}""",
)
caster = c.vertex_array(
    depthpr, [(c.buffer(V(verts, "f")), "3f 12x", "v"), (buf, "16f 16x/i", "M")]
)
prog["shade"].value = 3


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


def player(side, t, u, i, x, yaw):
    girl = side > 0
    hair, coat, skin = (
        ("291634", "166eaf", "e89672") if not girl else ("492039", "e61c59", "ffb284")
    )

    def ramp(a, b):
        return smooth((u - a) / (b - a))

    phase = 2 * pi * 4 * u
    beat = sin(phase) if i in (4, 5) else 0
    spin = sin(pi * ramp(0.03, 0.72)) if i == 5 else 0
    flutter = sin(phase - 0.75) if i in (4, 5) else 0
    chuckle = sin(pi * ramp(0.47, 0.99)) if i == 7 else 0
    bounce = 0.066 * chuckle * sin(18 * t)
    wave = sin(pi * ramp(0.42, 1)) if i == 3 else 0
    step = (
        sin(4 * pi * ramp(0.41, 1))
        if i == 9
        else sin(2 * pi * ramp(0.015, 0.64)) if i == 10 else 0
    )
    look = [
        -0.32 + 0.48 * ramp(0.19, 0.37) - 0.23 * ramp(0.7, 0.81),
        0.13,
        -0.25 + 0.51 * ramp(0.32, 0.68),
        0.24 - 0.35 * ramp(0.24, 0.49),
        0,
        0,
        -0.36 + 0.84 * ramp(0.18, 0.51) - 0.72 * ramp(0.64, 0.9),
        0.25 - 0.4 * ramp(0.37, 0.59),
        0,
        -0.3 * side,
        0,
        0,
    ][i]
    bow = sin(pi * ramp(0.04, 0.97)) if i == 1 else 0
    pray = sin(pi * ramp(0.13, 1.1)) if i == 0 else 1 if i == 1 else 0
    shy = sin(pi * ramp(0.12, 1.13)) if i == 6 else 0
    hug = ramp(0.04, 0.64) if i == 10 else 1 if i == 11 else 0
    wonder = ramp(0.42, 0.76) if i in (0, 2, 3, 7, 8, 9) else 1

    sway = 0.035 * sin(t * 2.6) + 0.19 * beat + 0.044 * step
    *_, pitch, roll, twist = acting.cue(i, t, u, side)
    reed = (
        keys(u, (0, -0.39), (0.2, 0.024), (0.32, 0), (0.52, 0), (1, -0.17))
        if i == 8
        else 0
    )
    peek = keys(
        u,
        (0, 0),
        (0.15, -0.28),
        (0.33, 0.28),
        (0.45, 0.29),
        (0.64, -0.25),
        (0.83, 0.14),
        (1, 0),
    )
    if i == 5:
        yaw = keys(u, (0, 0), (0.18, -0.47), (0.59, 6.57), (0.7, 6.15), (1, 2 * pi))
        look -= 0.86 * sin(yaw)
        spin = keys(
            u,
            (0, 0),
            (0.21, 0.13),
            (0.41, 1),
            (0.55, 0.92),
            (0.74, 0.05),
            (0.84, 0.2),
            (1, 0),
        )
        sway *= 0.58
    if i == 6:
        look += peek * 0.73
    if i == 7:
        look += 0.49 * ramp(0.76, 0.94) - 0.12 * ramp(0.17, 0.28)
    if i == 9:
        sway += 0.078 * step
    if i == 10:
        hug = keys(
            u, (0, 0), (0.18, 0.18), (0.30, 0.33), (0.48, 1), (0.59, 0.88), (0.71, 1)
        )
        sway += keys(u, (0, 0), (0.3, -0.08), (0.49, 0.125), (0.68, -0.11), (1, 0))
    p = T(x, 0, 0) @ R(yaw + (0.2 * beat if i == 4 else 0.11 * beat))
    for sign in (-1, 1):
        heel = max(0, -sign * beat)
        stride = -sign * step
        leg = p @ T(0, 0.69, 0) @ R(-heel * 0.63 - 0.35 * stride, 0) @ T(0, -0.69, 0)
        if i in (4, 5):
            leg = leg @ T(0.026 * sign * heel, 0.081 * heel, 0) @ R(0.14 * heel, 0)
        box(
            leg,
            sign * 0.19,
            0.39,
            0,
            0.319,
            0.71,
            0.38,
            "43306b" if not girl else "ac1c51",
        )
        box(
            leg,
            sign * 0.19,
            0.10,
            0.062,
            0.36,
            0.184,
            0.54,
            "fff4c2" if not girl else "fa4266",
        )
        box(leg, sign * 0.19, 0.035, 0.064, 0.36, 0.06, 0.55, "ffae31")
        if girl:
            box(leg, sign * 0.19, 0.298, 0, 0.35, 0.048, 0.441, "ffb21d", 1)
            for j in range(5):
                box(
                    leg,
                    sign * 0.19 + 0.073 * (j - 2),
                    0.251 + 0.026 * sin(t * 14 + j),
                    0.238,
                    0.056,
                    0.069,
                    0.065,
                    "ffdf60" if j % 2 else "fff8cd",
                    1.12,
                )
        # pelvis follows planted foot, chest rides the step
    lift = (
        0.017 * sin(t * 3.1) + 0.048 * beat**2 - 0.055 * abs(step) - 0.06 * bow + bounce
    )
    if i == 5:
        lift += keys(
            u,
            (0, 0),
            (0.21, -0.13),
            (0.34, 0.19),
            (0.48, 0.08),
            (0.57, -0.09),
            (0.69, 0.09),
            (1, 0),
        )
    if i == 6:
        lift += peek
    if i == 7:
        lift += keys(
            u,
            (0, 0),
            (0.22, 0.14),
            (0.46, -0.08),
            (0.57, 0.12),
            (0.62, -0.08),
            (0.68, 0.07),
            (0.73, -0.06),
            (1, 0),
        )
    torso = (
        p
        @ T(sway, 0.72 + lift, 0)
        @ R(0.58 * bow - 0.09 * chuckle, 0)
        @ R(0.12 * flutter - 0.049 * sin(t * 3) - shy * 0.15 + 0.079 * wave, 2)
        @ R(0.17 * flutter + 0.09 * step + twist, 1)
        @ R(-roll * 0.45, 2)
    )
    box(torso, 0, 0.42, 0, 0.79, 0.88, 0.48, coat)
    box(torso, 0, 0.77, 0, 0.8, 0.112, 0.52, "ffd361")
    if girl:
        for j in range(6):
            box(
                torso,
                -0.017 * j * flutter,
                0.27 - j * 0.106 + 0.012 * j * spin,
                0,
                0.83 + 0.056 * j + 0.12 * j * spin,
                0.111,
                0.58 + 0.038 * j + 0.086 * j * spin,
                coat if j != 5 else "ffb730",
            )
        for j in range(9):
            box(
                torso,
                0.32 - 0.078 * j,
                0.806 - 0.081 * j,
                0.33,
                0.134,
                0.126,
                0.047,
                "ff923b",
            )
        for j in range(10):
            drift = 0.038 * sin(t * 3 - j * 0.47) + 0.092 * spin + 0.021 * flutter
            box(
                torso,
                0.39 + j * drift,
                0.75 - 0.106 * j + 0.06 * j * spin,
                -0.32 - j * 0.046 - j * 0.045 * spin,
                0.32,
                0.161,
                0.182,
                "ff8138" if j != 9 else "ffcf2f",
            )
    else:
        for j in range(3):
            box(torso, 0, 0.54 - 0.14 * j, 0.25, 0.048, 0.05, 0.042, "ffe370")
        box(torso, -0.275, 0.44, 0.281, 0.14, 0.95, 0.075, "67f5ec")
    for sign in (-1, 1):
        if acting.gesture(box, T, R, torso, i, t, u, sign, coat, skin):
            continue
        if i in (0, 1, 4, 8, 9, 10, 11):

            def segment(a, b, w, c):
                v = b - a
                m = torso @ T(*((a + b) / 2))
                axis = norm(v)
                ax = norm(np.cross(axis, [0, 0, 1]))
                m[:3, :3] = m[:3, :3] @ V([ax, axis, np.cross(ax, axis)]).T
                box(m, 0, 0, 0, w, np.linalg.norm(v) + 0.057, w, c)

            A = V([sign * 0.49, 0.69, 0])
            E = V(
                [
                    sign * (0.55 - 0.173 * pray),
                    0.34 + 0.017 * pray,
                    0.095 + 0.161 * pray,
                ]
            )
            F = V(
                [
                    sign * (0.56 - 0.448 * pray),
                    0.02 + 0.683 * pray,
                    0.205 + 0.291 * pray,
                ]
            )
            if i == 8:
                A = V([sign * 0.46, 0.7, 0.0])
                E = V([sign * 0.53, 0.46, 0.34])
                F = V([sign * 0.365 + 0.13, 1.02 + 0.053 * sign + reed, 0.6])
            if i >= 10:
                hgt = 0.59 + 0.144 * side
                A = V([sign * 0.47, hgt, 0])
                E = V(
                    [
                        sign * (0.77 - 0.21 * hug),
                        hgt - 0.085 + 0.089 * hug,
                        0.43 + 0.28 * hug,
                    ]
                )
                F = V(
                    [sign * (0.92 - 0.62 * hug), hgt + 0.132 * hug, 0.85 + 0.434 * hug]
                )
            if i == 9 or i == 10:
                opening = 1 if i == 9 else 1 - ramp(0, 0.25)
                reach = ramp(0.16, 0.93) if i == 9 else 1
                hgt = 0.59 + 0.144 * side
                a0 = V([sign * 0.47, hgt, 0])
                e0 = V([sign * 0.55, hgt - 0.33, 0.12])
                f0 = V([sign * 0.55, hgt - 0.64, 0.26])
                if sign == -side:
                    e0 += reach * V([sign * 0.06, 0.22, 0.16])
                    f0 += reach * V([sign * 0.12, 0.676 - 0.144 * side, 0.195])
                A = opening * a0 + (1 - opening) * A
                E = opening * e0 + (1 - opening) * E
                F = opening * f0 + (1 - opening) * F
            segment(A, E, 0.244, coat)
            segment(E, F, 0.221, coat)
            box(torso, *F, 0.207, 0.234, 0.183, skin)
            box(torso, *(F * 0.78 + E * 0.22), 0.235, 0.046, 0.219, "ffc62d")
            continue
    if i >= 3 and not girl:
        pos = (torso @ T(0.265, 0.6, 0.328))[:3, 3]
        if i < 10:
            bloom(*pos, 0.124, "ffab19")
    if i == 8:
        flute = torso @ T(0.35, 1.136 + reed, 0.58) @ R(0.12, 2)
        box(flute, 0, 0, 0, 1.82, 0.092, 0.09, "ffb322", 1.04)
        for k in range(7):
            box(flute, 0.12 * k - 0.23, 0, 0.044, 0.042, 0.049, 0.02, hair)
        for k in [-1, 1]:
            box(flute, 0.82 * k, 0, 0, 0.055, 0.116, 0.108, "f1286a")
    tilt = (
        0.095 * sin(t * 2.6)
        + 0.24 * shy
        + 0.12 * flutter
        - 0.13 * wave
        + 0.17 * chuckle
        + side * 0.115 * hug
    )
    nod = 0.11 * sin(t * 4.7) * chuckle + 0.086 * wave + 0.15 * pray - 0.15 * spin
    tilt += roll
    nod += pitch
    if i == 6:
        tilt -= peek * 0.52
    h = (
        torso
        @ T(0, 1.45, -0.079 * hug)
        @ R(0.14 * bow + 0.29 * shy - 0.195 * (i in (0, 2)) * wonder - 0.065 + nod, 0)
        @ R(look + 0.064 * sin(t * 2.4) - 0.16 * side * hug, 1)
        @ R(tilt, 2)
    )
    box(h, 0, 0.053, 0, 1.18, 1.009, 0.965, skin)
    box(h, 0, -0.475, 0, 1.001, 0.108, 0.943, skin)
    box(h, 0, -0.536, 0, 0.747, 0.093, 0.905, skin)
    box(h, 0, 0.54, 0, 1.29, 0.32, 1.086, hair)
    box(h, 0, -0.035, -0.443, 1.24, 1.22 if not girl else 1.71, 0.37, hair)
    for j in range(7):
        top = (
            [0.36, 0.41, 0.45, 0.46, 0.43, 0.36, 0.34]
            if girl
            else [0.42, 0.35, 0.32, 0.375, 0.41, 0.455, 0.45]
        )
        box(h, (j - 3) * 0.172, top[j], 0.503, 0.177, 0.17, 0.119, hair)
        if not girl and j in (3, 4, 5):
            box(h, (j - 3) * 0.17, 0.714, 0.3, 0.18, 0.16, 0.48, hair)
    if girl:
        box(h, 0, 0.202, 0.502, 0.064, 0.079, 0.027, "c31154")
        for j in range(4):
            box(
                h,
                -0.557,
                0.58 - j * 0.155,
                0.479,
                0.15,
                0.147,
                0.183,
                "fff0ae" if j % 2 else "ff384f",
                1,
            )
        for j in range(7):
            box(
                h,
                -0.564 + 0.061 * sin(t * 3 - j * 0.53) - 0.091 * spin * j,
                -0.36 - j * 0.153,
                -0.302 - 0.041 * spin * j,
                0.25,
                0.221,
                0.32,
                hair if j != 5 else "ff9b30",
            )
    if girl and i >= 2:
        pos = (h @ T(-0.496, 0.384, 0.614))[:3, 3]
        if i < 10:
            bloom(*pos, 0.159 * (smooth((u - 0.35) * 4) if i == 2 else 1), "ffae14")
    acting.features(box, T, R, h, i, t, u, side, hair, skin)


digits = [
    ["111", "100", "111", "101", "111"],
    ["111", "001", "010", "010", "010"],
    ["111", "101", "111", "101", "111"],
    ["111", "101", "111", "001", "111"],
    ["0100111", "1100101", "0100101", "0100101", "1110111"],
    ["0100010", "1100110", "0100010", "0100010", "1110111"],
    ["0100111", "1100001", "0100111", "0100100", "1110111"],
    ["010", "110", "010", "010", "111"],
    ["111", "001", "111", "100", "111"],
    ["111", "001", "111", "001", "111"],
    ["101", "101", "111", "001", "001"],
    ["111", "100", "111", "001", "111"],
]


def spark(x, y, z, w, c="fff8bb"):
    B(x, y, z, w, w * 0.21, w * 0.23, c, 1.3)
    B(x, y, z, w * 0.21, w, w * 0.23, c, 1.3)


def heart(x, y, z, w, c="ff2466"):
    if w < 0.001:
        return
    for j, n in enumerate([1, 3, 5, 7, 7, 6]):
        if j < 5:
            B(x, y + j * w, z, w * n, w * 1.01, w * 1.6, c, 1.04)
        else:
            for side in [-1, 1]:
                B(x + side * 1.94 * w, y + j * w, z, w * 2.3, w, w * 1.6, c, 1.04)


def bloom(x, y, z, w, c):
    if w <= 0.001:
        return
    for j in range(5):
        a = j * 2 * pi / 5
        box(T(x, y, z) @ R(a, 2), 0, 0.59 * w, 0, w * 0.76, w * 0.97, w * 0.46, c, 1)
    B(x, y, z + 0.34 * w, 0.82 * w, 0.82 * w, 0.47 * w, "ffb729", 1.13)


def lotus(x, y, z, w, t):
    for j in range(12):
        lift = 0.083 + 0.074 * sin(t * 3.14 + j * 0.524)
        p = T(x, y + j * 0.0007 * w, z) @ R(j * pi / 6 + t * 0.14) @ R(-lift, 0)
        box(
            p,
            0,
            0,
            0.74 * w,
            0.44 * w,
            0.105 * w,
            0.91 * w,
            "ff79be" if j % 2 else "fface9",
            1.02,
        )
        box(
            p,
            0,
            0.062 * w,
            1.12 * w,
            0.27 * w,
            0.072 * w,
            0.38 * w,
            "fff1d6" if j % 2 else "ffdae2",
            1.02,
        )
    B(x, y + 0.04 * w, z, w, 0.11 * w, w, "ffcd56", 1)


def lantern(x, y, z, w):
    B(x, y, z, 0.64 * w, 0.84 * w, 0.64 * w, "ff9653", 1.1)
    B(x, y - 0.23 * w, z, 0.663 * w, 0.27 * w, 0.663 * w, "ffdb6d", 1.25)
    for a in [-1, 1]:
        B(x, y + a * 0.441 * w, z, 0.67 * w, 0.063 * w, 0.67 * w, "fc456d")


def cloud(x, y, z, w):
    for j in range(9):
        B(
            x + rand(-1.2, 1.2) * w,
            y + rand(-0.39, 0.25) * w,
            z + rand(-0.6, 0.6) * w,
            w,
            w * 0.62,
            w,
            pick(["ffe2ed", "ffe8ff", "ffcfeb", "e9d7ff"]),
        )


def scene(i, t, u, q):
    global data
    random.seed(i * 109 + 32)
    top, horizon = [
        "321678 f385a5",
        "e45556 ffd487",
        "ff7cab fff3ae",
        "5dd5ff ffe6e4",
        "272282 78efff",
        "ed66d5 ffdc93",
        "ff7fb1 fff2c2",
        "50bdff fff6bd",
        "260670 cf7cf6",
        "4d0b95 ff89ce",
        "fc6296 ffe3b0",
        "6d68e2 ffd796",
    ][i].split()
    sky["top"].value = color(top)
    sky["horizon"].value = prog["haze"].value = color(horizon)
    prog["tint"].value = (1.13, 1.08, 1.13)
    if i in [0, 8, 9, 10, 11]:
        for j in range(19):
            cloud(
                rand(-13, 13) + 0.38 * sin(t * 0.7 + j),
                rand(-2.6, 0.28),
                rand(-14, -4),
                rand(0.9, 2.4),
            )
        for j in range(58):
            spark(
                rand(-8, 8),
                rand(-0.1, 9),
                rand(-13, -3),
                0.026 + 0.113 * (0.5 + 0.5 * cos(t * 3 + j)),
            )
    if i == 0:
        for j in range(44):
            lantern(
                rand(-7, 7) + 0.28 * sin(t * 1.01 + j),
                ((rand(0, 11) + t * (0.45 + 0.13 * sin(j))) % 11) - 2,
                rand(-10, -2),
                rand(0.2, 0.72),
            )
        B(0, -0.25, 0, 5, 0.5, 3, "b087cf")
    if i == 1:
        for j in range(12):
            z = -j * 1.42
            B(0, -0.135, z, 6, 0.257, 1.418, "e5946e")
            B(0, -0.015, z, 1.42, 0.025, 1.41, "d53f58")
            B(0, 4.28, z, 4.55, 0.46, 0.53, "eb7a43")
            for side in [-1, 1]:
                x = side * 1.93
                B(x, 2.2, z, 0.39, 4.43, 0.43, "b54951")
                for h in [0.22, 3.5, 3.7, 4]:
                    B(x, h, z, 0.68, 0.15, 0.64, "ffc359")
                B(0.652 * side, 0.003, z, 0.05, 0.005, 1.406, "ffc153")
                B(side * 1.05, 0.09, z, 0.36, 0.16, 0.34, "913c2a")
                glow = smooth((u - 0.027 * j) * 7)
                h = glow * (0.235 + 0.059 * sin(t * 8 + j))
                if h > 0.002:
                    B(side * 1.05, 0.17 + h / 2, z, 0.114, h, 0.117, "ff9437", 1.26)
                    B(
                        side * 1.05 + 0.026 * sin(10 * t + j),
                        0.17 + h * 0.89,
                        z,
                        0.07,
                        h * 0.64,
                        0.075,
                        "fff498",
                        1.36,
                    )
        B(0, -0.148, 1, 5, 0.27, 1, "f8a964")
        bell = T(0, 4, -1.4) @ R(0.29 * sin(t * 7) * sin(pi * u), 2)
        for j in range(5):
            box(
                bell, 0, -0.36 - j * 0.08, 0, 0.24 + j * 0.085, 0.084, 0.48, "ffb432", 1
            )
        box(bell, 0, -0.21, 0, 0.056, 0.79, 0.05, "c27832")
        box(bell, 0, -0.77, 0, 0.13, 0.14, 0.138, "9c5d2a")
    if i == 2:
        B(0, -0.24, 0, 14, 0.47, 9, "7bcc9d")
        for j in range(6):
            B(-1.43 + j * 0.099, j * 0.65, -1.48, 0.66, 0.74, 0.72, "934555")
        for j in range(8):
            box(
                T(-1, 2.07, -1.49) @ R(j * 0.76, 1) @ R(-0.93, 2),
                0,
                1.18,
                0,
                0.29,
                2.4,
                0.28,
                "963c54",
            )
        for j in range(160):
            x, z = rand(-4.2, 2.85), rand(-4.6, -0.67)
            h = 4.54 - 0.124 * (x + 1) ** 2 + rand(-0.41, 0.61)
            B(
                x + 0.078 * sin(t * 1.8 + z),
                h + 0.039 * sin(t * 2 + x),
                z,
                0.95,
                0.78,
                1,
                pick(["ff5080", "fe83ae", "ffbed9", "ed3382"]),
            )
        for j in range(60):
            x, z = rand(-2.5, 2.3), rand(-1.4, 0.85)
            y = (rand(0, 5) - t * 1.53) % 5
            if z > 0 and abs(x) < 0.71:
                continue
            box(
                T(x + 0.34 * sin(t + j), y, z) @ R(t * 3 + j, 2),
                0,
                0,
                0,
                0.115,
                0.08,
                0.08,
                "ff6190" if j % 2 else "fff095",
                1.2,
            )
        for j in range(24):
            a = j * 0.262
            w = 0.24 * smooth((u - 0.15 - j * 0.016) * 4)
            if w > 0.001:
                B(
                    1.58 * cos(a),
                    w * 0.39,
                    1.06 * sin(a),
                    0.047,
                    0.78 * w,
                    0.04,
                    "059460",
                )
                bloom(1.58 * cos(a), w * 0.86, 1.06 * sin(a), w, "fff1bd")
        blossom = smooth((u - 0.035) / 0.41)
        if blossom < 1:
            bloom(-1.14 + 0.68 * blossom, 4.25 - 1.69 * blossom, 0.53, 0.177, "ffad19")
    if i in [3, 6, 7]:
        B(0, -0.3, 0, 18, 0.59, 14, "75bd73")
        if i == 3:
            for j in range(24):
                a = j * pi / 23
                bloom(
                    1.79 * cos(a),
                    1.62 + 1.79 * sin(a),
                    -0.9 - 0.01 * j,
                    0.28 + 0.054 * sin(4 * t + j),
                    "ff518b" if j % 2 else "fff2e2",
                )
            for sign in [-1, 1]:
                x = sign * (0.91 + 2.26 * smooth((u - 0.04) / 0.52))
                B(sign * 1.79, 0.82, -0.9, 0.142, 1.66, 0.14, "1f816a")
                B(x, 2, 1.26, 1.8, 5, 0.14, "0cabb2")
                for k in range(7):
                    B(x + 0.25 * (k - 3), 2, 1.37, 0.19, 4.88, 0.08, "128fa5")
                for k in [-1, 1]:
                    B(x + k * 0.79, 2, 1.41, 0.07, 5, 0.05, "ffd857", 1)
                B(x - sign * 0.41, 1.73, 1.47, 0.168, 0.168, 0.07, "ffb138", 1.2)
        for j in range(78):
            x, z = rand(-6, 6), rand(-6, -1)
            y = rand(0.54, 3.09 if i != 3 else 1.36)
            tilt = 0.103 * sin(t * 2.31 + z + 0.67 * x)
            if i == 7:
                y *= 0.69 + 0.31 * smooth((u - 0.38 - abs(x) * 0.032) * 4.5)
            box(T(x, 0, z) @ R(-tilt, 2), 0, y / 2, 0, 0.092, y, 0.092, "41ad78")
            x += y * sin(tilt)
            y *= cos(tilt)
            bloom(
                x,
                y,
                z,
                rand(0.183, 0.49),
                (
                    pick(["ffbb12", "ffed46", "ff9825"])
                    if i == 7
                    else pick(["ff3676", "ff75a6", "fff3dc"])
                ),
            )
        if i == 6:
            for j in range(0):
                x = rand(-1.67, 1.67)
                h = 1.19 + 0.34 * sin(pi * u) + 0.12 * sin(j + t * 2)
                z = 0.8 + 0.014 * j
                B(x, h * 0.5, z, 0.055, h, 0.052, "289753")
                bloom(x, h, z, 0.22, "ff3c66" if j % 2 else "ff93be")
        if i == 7:
            for j in range(7):
                k = smooth((u - 0.51 - j * 0.035) * 3.5)
                if k > 0:
                    heart(
                        (-1) ** j * (1.06 + 0.28 * sin(j + t)),
                        1.91 + k * (1.4 + 0.48 * cos(j)),
                        -0.62 - j * 0.092,
                        k * 0.058 * (1 - 0.68 * smooth((u - 0.83) * 6)),
                    )
    if i in [4, 5]:
        B(0, -0.2, 0, 50, 0.32, 30, "257ccd" if i == 4 else "c257a9")
        for j in range(146):
            B(
                rand(-9, 9) + 0.25 * sin(2 * t + j),
                -0.03 + j * 0.000031,
                rand(-11, 3) + 0.055 * cos(3 * t + j),
                rand(0.1, 1.1),
                0.012,
                0.057,
                "ffa9e2" if i == 5 else "7addff",
                0.82 + 0.4 * sin(j + t * 4),
            )
        for j in range(12):
            lotus(
                rand(-8, 8) + 0.21 * cos(t + j),
                0.014 + 0.03 * sin(t * 2 + j),
                rand(-10, -2.5),
                rand(0.29, 0.84),
                t,
            )
        if i == 4:
            for j in range(4):
                k = (4 * u + j * 0.5) % 2 / 2
                for a in range(32):
                    ang = a * pi / 16
                    B(
                        0.23 * (-1) ** j + k * 1.45 * cos(ang),
                        0.003,
                        k * 1.45 * sin(ang),
                        0.052 * (1 - k),
                        0.02,
                        0.057 * (1 - k),
                        "c4ffff",
                        1.23,
                    )
            for sign in [-1, 1]:
                k = (4 * u + 0.25 * (1 - sign)) % 1
                for j in range(11):
                    a = j * 2 * pi / 11
                    spark(
                        sign * 0.24 + 0.66 * k * cos(a),
                        0.026 + 0.98 * k * (1 - k) * (0.72 + 0.42 * cos(j)),
                        0.14 + 0.54 * k * sin(a),
                        0.046 * (1 - k),
                        "bcffff",
                    )
        else:
            lotus(0, -0.183, 0, 1.62, t)
            for j in range(32):
                a = j * 0.19635 + t * 1.8
                spark(
                    1.32 * cos(a),
                    0.32 + j * 0.072 + 0.12 * sin(t * 4 + j * 0.33),
                    1.41 * sin(a),
                    0.071 + 0.037 * cos(j + t * 4),
                    "ffec7b",
                )
    if i == 4:
        bloom(
            -0.58 + 0.11 * sin(t * 3),
            0.051 + 0.96 * (1 - smooth(u * 2.5)),
            0.364,
            0.127,
            "ffad19",
        )
    if i == 8:
        for j in range(-20, 21):
            x = 0.119 * j
            y = 2.45 - sqrt(max(0, 2.45**2 - x * x))
            B(x, y - 0.37, -0.31, 0.122, 0.764 - 0.009 * abs(j), 1.6, "fff0b0", 1.16)
        for j in range(6):
            k = (t * 0.44 + j / 6) % 1
            x = 0.96 + 0.3 * sin(k * 6 + j)
            v = sin(pi * k) ** 0.5
            note = T(x, 1.73 + 2.2 * k, -0.37) @ R(0.32 * sin(k * 8 + j), 2)
            box(note, 0, 0, 0, 0.19 * v, 0.135 * v, 0.11, "ffce6c", 1.2)
            box(note, 0.067 * v, 0.16 * v, 0, 0.05 * v, 0.34 * v, 0.04, "ffce6c", 1.2)
            box(note, 0.117 * v, 0.313 * v, 0, 0.14 * v, 0.064 * v, 0.05, "ffce6c", 1.2)
    if i == 9:
        for j in range(-8, 9):
            prog1 = smooth((u - 0.028 * abs(j)) * 2.6)
            B(
                j * 0.45,
                (
                    -0.19 - 4 * (1 - smooth((u - 0.008 * abs(j) + 0.04) * 6.8))
                    if abs(j) < 4
                    else -0.19
                ),
                0,
                0.447,
                0.36,
                1.84,
                "fa86dd" if j % 2 else "ffcb9b",
                1,
            )
        for j in range(72):
            a = pi * 2 * j / 72
            x = 16 * sin(a) ** 3
            y = 13 * cos(a) - 5 * cos(2 * a) - 2 * cos(3 * a) - cos(4 * a)
            k = smooth((u - j / 117) * 13)
            r = 1 + 0.05 * sin(t * 7) * smooth((u - 0.55) * 3)
            if k > 0.01:
                spark(
                    x * 0.19 * r,
                    2.63 + y * 0.16 * r,
                    -1.62,
                    (0.17 + 0.049 * cos(t * 5 + j)) * k,
                    "ffe78e",
                )
    if i == 10:
        B(0, -0.16, 0, 12, 0.3, 5, "ffbad3")
        for j in range(118):
            a = j * 0.47 + t * 1.21
            r = 1.6 + rand(0, 1.35)
            y = (rand(0, 5) + t * 0.92) % 5
            c = pick(["ff1c60", "ff7091", "ffff96"])
            w = (
                1
                - smooth((sin(a) + 0.11) * 5)
                * smooth((y - 0.75) * 3)
                * smooth((3.32 - y) * 4)
            ) * sin(pi * y / 5) ** 0.5
            if w > 0.01:
                box(
                    T(r * cos(a), y, r * sin(a)) @ R(a, 2) @ R(t * 2 + j),
                    0,
                    0,
                    0,
                    0.137 * w,
                    0.077 * w,
                    0.052 * w,
                    c,
                    1,
                )
        heart(0, 3.16 + 0.13 * sin(t * 4), -0.62, 0.17 * smooth((u - 0.42) * 3))
    if i == 11:
        for j in range(14):
            ang = j * pi / 7
            w = smooth((u - 0.47 - j * 0.01) * 3.81)
            if w > 0.01:
                p = T(1.76 * sin(ang), 0.023, 1.76 * cos(ang)) @ R(-pi * 0.49, 0)
                for a in range(5):
                    box(
                        p @ R(a * 2 * pi / 5 + t * 0.56, 2),
                        0,
                        0.17 * w,
                        0,
                        w * 0.19,
                        w * 0.24,
                        0.062,
                        "ffba22",
                        1,
                    )
                box(p, 0, 0, 0.052, 0.18 * w, 0.18 * w, 0.063, "fff8c0", 1)
        B(0, -0.39, 0, 1.64, 0.76, 1.65, "ffb461")
        for j in range(60):
            a = j * pi / 30
            r = 4.14 + smooth((u - 0.43) * 2.1) * (0.8 + sin(j) * 0.51)
            p = R(a) @ T(0, 0, r)
            box(p, 0, -0.19, 0, 0.374, 0.34, 0.97, "fff5c9" if j % 5 else "ffae3b", 1)
            box(p, 0, -0.38 - 0.004 * (j % 3), -1.52, 0.375, 0.30, 2.4, "f393ba", 1)
            if j % 5 == 0:
                for row, line in enumerate(digits[(-j // 5) % 12]):
                    for l, b in enumerate(line):
                        if b == "1":
                            box(
                                p,
                                -(l - (len(line) - 1) / 2) * 0.109,
                                0.058
                                + smooth((u - 0.55) * 2.3) * (0.6 + 0.35 * sin(j)),
                                (2 - row) * 0.109,
                                0.103,
                                0.1,
                                0.105,
                                "5c287c",
                                1,
                            )
        for j in [1, 2]:
            elapsed = min(1, u / 0.69)
            angle = 1.08 * j - (1 - (1 - elapsed) ** 2) * (1.36 if j == 1 else 5.96)
            length = 1.93 if j == 1 else 2.82
            box(
                R(angle),
                0,
                -0.118 + 0.034 * j,
                length * 0.5,
                0.105,
                0.031,
                length,
                "372063",
            )


@lru_cache(None)
def glyph(w, ital):
    hindi = any(2304 <= ord(ch) < 2432 for ch in w)
    if hindi and not features.check("raqm"):
        raise RuntimeError("Enable RAQM for Hindi")
    family = (
        "Noto Sans Devanagari:style=Bold"
        if hindi
        else "Fraunces:style=Bold" + (" Italic" if ital else "")
    )
    path = opt.font or subprocess.check_output(
        ["fc-match", family, "-f", "%{file}"], text=True
    )
    if hindi and not opt.font and "Devanagari" not in path:
        raise ValueError("Install Noto Sans Devanagari or pass --font")
    font = ImageFont.truetype(path, 52)
    left, top, right, bottom = font.getbbox(w, anchor="ls", stroke_width=1)
    im = Image.new("L", (right - left + 8, bottom - top + 8))
    ImageDraw.Draw(im).text(
        (4 - left, 4 - top),
        w,
        fill=255,
        font=font,
        anchor="ls",
        stroke_width=1,
        stroke_fill=255,
    )
    a = np.asarray(im) > 112
    y, x = np.nonzero(a)
    if not len(x):
        raise ValueError("Empty shaped word")
    wid = x.max() - x.min() + 1
    hi = ~a[y - 1, x]
    lo = ~a[y + 1, x]
    return wid, x - x.min(), 4 - top - y, hi, lo


def verse(s, i, t, u):
    rows = s.get("text", "").splitlines()
    if rows and i in (3, 5, 8, 9, 11):
        rows = [" ".join(rows)]
    # Local coordinates on the set. No camera transforms.
    basis = I
    width = [1.92, 2.02, 3.33, 4.73, 1.21, 5.82, 1.61, 2.58, 2.94, 3.85, 2.62, 8.85][i]
    palette = [
        ("a63918", "8b1730"),
        ("ffd48d", "ffecab"),
        ("fffbea", "ffe041"),
        ("a91455", "a91455"),
        ("b6fcff", "fffaa3"),
        ("a21065", "a21065"),
        ("ffe9dc", "ffff98"),
        ("8c1849", "d0164c"),
        ("6e2973", "6e2973"),
        ("692663", "692663"),
        ("ffedb2", "ffedb2"),
        ("7a1247", "7a1247"),
    ][i]
    if i == 0:
        h = 3.88 + 0.49 * u + 0.047 * sin(2.6 * t) + 0.54 * smooth((u - 0.88) / 0.15)
        basis = (
            T(0.13 * sin(2.1 * t), h, 0.16)
            @ R(0.108 * sin(t * 1.47))
            @ R(0.055 * sin(2 * t), 2)
        )
        for j in range(27):
            a = (j - 13) * 0.095
            w = 1.21 * cos(a) ** 0.62
            box(
                basis,
                0,
                0.995 * sin(a),
                -0.75,
                2 * w,
                0.129,
                w * 1.25,
                "ff9830" if j % 2 else "ffac3b",
                1.10,
            )
            for side in [-1, 1]:
                box(
                    basis,
                    side * (w - 0.047),
                    0.995 * sin(a),
                    -0.75,
                    0.132,
                    0.123,
                    w * 1.18,
                    "ff581e",
                    1.04,
                )
        for side in [-1, 1]:
            box(basis, 0, side * 0.983, -0.75, 1.05, 0.15, 0.83, "9b2130")
            box(basis, 0, side * 0.917, -0.75, 1.26, 0.045, 0.941, "ffdd5e", 1.06)
        for j in range(-2, 3):
            box(
                basis,
                j * 0.147,
                -1.19,
                -0.71,
                0.027,
                0.37 - 0.08 * abs(j),
                0.04,
                "ffbf52",
            )
            box(
                basis,
                j * 0.147,
                -1.339 + 0.043 * abs(j),
                -0.71,
                0.081,
                0.178,
                0.091,
                "ff2341",
            )
    if i == 1:
        basis = T(0, 0.033, 1.31) @ R(-pi / 2, 0)
        box(basis, 0, 0, -0.03, 2.43, 2.66, 0.038, "991039")
        for side in [-1, 1]:
            for k in range(3):
                box(basis, side * (1.096 + 0.047 * k), 0, 0, 0.02, 2.65, 0.01, "ffbd73")
            for j in range(23):
                box(
                    basis @ T(1.114 * side, -1.22 + 0.112 * j, 0.013) @ R(pi / 4, 2),
                    0,
                    0,
                    0,
                    0.066,
                    0.066,
                    0.015,
                    "ffb64c",
                )
            for j in range(35):
                box(basis, 0.068 * (j - 17), -1.39, 0, 0.035, 0.16, 0.03, "ffca78")
    if i == 2:
        basis = T(-0.08, 4.36, 0.51)
        for j in range(-14, 15):
            B(
                j * 0.154 - 0.08,
                4.33 + 0.039 * sin(j + t),
                0.114,
                0.16,
                1.37 + 0.105 * cos(j * 0.96),
                0.39,
                "bf1f59" if j % 3 else "d11b61",
            )
        for j in range(130):
            xx = rand(-3.25, 3.3)
            h = rand(-0.92, 1.18) - 0.128 * xx * xx
            y = 4.46 + h + 0.081 * sin(t * 1.8 + j)
            w = rand(0.29, 0.65)
            B(
                xx,
                y,
                -0.15 + rand(-0.18, 0.18),
                w,
                w,
                w,
                pick(["c72c6a", "d0275c", "bd225e", "de327b"]),
            )
            if abs(h) > 0.72 or abs(xx) > 2.1:
                bloom(xx, y, 0.255, 0.19, "ff7fa8")
    if i == 3:
        basis = T(0, 1.58, -0.378)
        for j in range(69):
            angle = (j - 34) * 0.043
            p = basis @ R(-angle, 2)
            box(p, 0, 1.83, -0.22, 0.102, 0.62, 0.32, "fff0ba", 1)
            for r in (1.54, 2.14):
                box(p, 0, r, -0.04, 0.102, 0.036, 0.067, "e7752b")
            if j % 5 == 0:
                bloom(
                    2.31 * sin(angle), 1.58 + 2.31 * cos(angle), -0.49, 0.196, "ff326c"
                )
    if i == 4:
        basis = T(0, 0.046, 0.94) @ R(-pi / 2, 0)
    if i == 5:
        basis = T(0, 0.272, 0) @ R(-pi / 2, 0)
        for j in range(88):
            p = basis @ R(j * pi / 44, 2)
            box(
                p,
                0,
                2.145,
                -0.02,
                0.186,
                0.866,
                0.057,
                "ffd3df" if j % 2 else "ffe3df",
                1,
            )
            box(p, 0, 2.556, 0.009, 0.194, 0.042, 0.062, "ffb31e", 1.11)
    if i == 6:
        basis = T(0, 1.045, 1.39)
        for j in range(-33, 34):
            x = 0.073 * j
            y = 1.06 + 0.069 * sin(4 * x + t)
            B(x, y * 0.5, 0.986, 0.044, y, 0.07, "1a8246")
            B(
                x,
                y,
                1.04,
                0.105,
                0.795 + 0.057 * sin(j),
                0.43,
                "116457" if j % 2 else "1b7150",
            )
            for m in [-1, 0, 1]:
                B(
                    x,
                    y + 0.21 * m,
                    1.286,
                    0.085,
                    0.22,
                    0.104,
                    pick(["125242", "1c6553", "156851"]),
                )
            if j % 2 == 0:
                bloom(x, y - 0.63 + 0.186 * cos(j), 1.09, 0.17, "fc5187")
            for l in [-1, 1]:
                bloom(
                    x,
                    y + l * (0.428 + 0.04 * sin(j + t)),
                    1.25 + 0.002 * j,
                    0.101,
                    "ff81a3" if j % 3 else "ff3755",
                )
    if i == 7:
        basis = T(0, 3.91, -0.63)
        for j in range(12):
            k = (j / 12 + t * 0.24) % 1
            heart(
                (-1) ** j * (1.60 + 0.12 * cos(j + t)),
                2.94 + 1.85 * k,
                -0.94,
                0.041 * sin(pi * k),
            )
    if i == 8:
        basis = T(0, -0.29, 0.578)
    if i == 9:
        basis = T(0, -0.28, 0.995)
        for j in range(-8, 9):
            h = (
                -0.28 - 4 * (1 - smooth((u - 0.008 * abs(j) + 0.04) * 6.8))
                if abs(j) < 4
                else -0.28
            )
            B(j * 0.45, h, 0.93, 0.445, 0.54, 0.07, "ffc584" if j % 2 else "ffde9d", 1)
            B(j * 0.45, h - 0.277, 0.94, 0.446, 0.047, 0.079, "b63b65")
    if i == 10:
        basis = T(0, 0.73, 0) @ R(-0.25 + 0.54 * smooth(u))
        for j in range(-51, 52):
            a = 0.036 * j
            p = basis @ R(a) @ T(0, 0.122 * sin(1.77 * a + t * 2.33), 1.84)
            box(p, 0, 0, 0, 0.077, 1.09, 0.083, "c21d51" if j % 2 else "c61b4d", 1)
            for k in [-1, 1]:
                box(p, 0, k * 0.505, 0.046, 0.08, 0.024, 0.022, "ffb240", 1.08)
    if i == 11:
        basis = T(0, 0.057, 0) @ R(-pi / 2, 0)
        for j in range(118):
            p = basis @ R(j * pi / 59, 2)
            box(p, 0, 3.19, -0.071, 0.205, 0.95, 0.066, "ffcc85", 1.04)
            for rad in (2.71, 3.66):
                box(p, 0, rad, -0.021, 0.22, 0.054, 0.04, "a72d5c")
    batches = []
    j = 0
    for row, line in enumerate(rows):
        metrics = [glyph(w, row == 1 or i in (5, 8, 10)) for w in line.split()]
        total = sum(m[0] for m in metrics) + 17 * (len(metrics) - 1)
        minimum = {3: 420, 5: 508, 6: 291, 8: 290, 9: 422, 10: 282, 11: 740}.get(i, 250)
        scale = min(width / total, width / minimum)
        if total > 900:
            raise ValueError("Split the phrase or enlarge its physical surface")
        offset = -total * 0.5
        for wid, xx, yy, hi, lo in metrics:
            dt = t - s["onsets"][j]
            j += 1
            if dt < -0.045:
                offset += wid + 17
                continue
            xx = xx.astype(float)
            yy = yy.astype(float)
            rnd = (xx * 37 + yy * 61) % 103 / 103
            k = np.clip((dt + 0.045 - 0.105 * xx / wid - 0.028 * rnd) / 0.119, 0, 1)
            k = k * k * (3 - 2 * k)
            x = (xx + offset) * scale
            y = (
                (yy - 16) * scale
                + (0.5 - row)
                * width
                * (0.169 if i in (2, 6) else 0.185 if i == 10 else 0.20)
                if len(rows) == 2
                else (yy - 16) * scale
            )
            z = 0.017 + 0 * x
            if i == 0:
                z = 0.077 - 0.15 * y * y - 0.019 * x * x
            if i == 1:
                y *= 1.37
            if i in (2, 6):
                y += (
                    0.069 * np.sin(4 * x + t)
                    if i == 6
                    else 0.066 * np.sin(x * 2.65 + t)
                )
            if i in (3, 5, 8, 11):
                R0 = {3: 1.83, 5: 2.145, 8: 2.45, 11: 3.19}[i]
                a = x / R0
                if i == 8:
                    x = (R0 - y) * np.sin(a)
                    y = R0 - (R0 - y) * np.cos(a)
                else:
                    if i == 5:
                        a = -a + 0.081 * sin(t * 2.4)
                    if i == 5:
                        x = -(R0 - y) * np.sin(a)
                        y = -(R0 - y) * np.cos(a)
                    else:
                        x = (R0 + y) * np.sin(a)
                        y = (R0 + y) * np.cos(a)
            if i == 4:
                y = y * 1.24 + 0.029 * np.sin(x * 14 - t * 6.31)
                z += 0.012 * np.sin(x * 9 + y * 4 - t * 5.7)
            if i == 7:
                y += (
                    0.107 * np.sin(3 * x + t * 2)
                    - 0.19 * x * x
                    + 0.147 * np.sin(pi * u)
                )
                z += 0.08 * np.cos(x * 5 + t)
            if i == 9:
                a = np.clip((u - 0.008 * abs(np.round(x / 0.45)) + 0.04) * 6.8, 0, 1)
                y -= 4 * (1 - a * a * (3 - 2 * a)) * (abs(x) < 1.568)
            if i == 10:
                a = x / 1.84
                x = 1.915 * np.sin(a)
                z = 1.915 * np.cos(a)
                y += 0.122 * np.sin(1.77 * a + t * 2.33)
            if i in (2, 4, 6, 7):
                y += (1 - k) * (0.11 + 0.11 * rnd) * (-1 if i in (4, 7) else 1)
            # Ink deposits, blossom tiles, and stitched foil, in object space
            mat = np.zeros((len(x), 4, 4), "f")
            mat[:, 3, 3] = 1
            mat[:, 0, 3] = x
            mat[:, 1, 3] = y
            mat[:, 2, 3] = z
            sz = scale * (1.07 if i not in (1, 4) else 1.44)
            mat[:, 0, 0] = mat[:, 1, 1] = sz * (0.002 + k)
            mat[:, 2, 2] = scale * (1.9 if i != 7 else 3) * k
            rgba = np.ones((len(x), 4), "f")
            rgba[:, :3] = (
                V(color(palette[row]))
                * (0.96 + 0.12 * rnd + 0.1 * hi - 0.06 * lo)[:, None]
            )
            if i == 4:
                rgba[:, :3] *= (1 + 0.17 * np.sin(12 * x + t * 6.3))[:, None]
            if i == 7:
                rgba[:, :3] = (
                    V(color("ac1441" if row else "492775")) * (1 + 0.15 * rnd)[:, None]
                )
                for v0 in range(min(27, len(x) // 34)):
                    idx = (v0 * 173 + 71 * j) % len(x)
                    if k[idx] < 0.94:
                        continue
                    heart(
                        x[idx],
                        3.901 + y[idx],
                        -0.455 - 0.00003 * v0,
                        0.0068,
                        "f32a6a" if row else "901758",
                    )
                for v0 in range(1):
                    idx = (v0 * 173 + 71 * j) % len(x)
                    if k[idx] < 0.93:
                        continue
                    heart(
                        x[idx],
                        3.91 + y[idx],
                        -0.468,
                        0.011 * (0.68 + 0.28 * sin(t * 6 + v0)),
                        "e82868" if row else "783057",
                    )
            batches.append(
                np.concatenate(
                    (
                        (basis.astype("f") @ mat).transpose(0, 2, 1).reshape(-1, 16),
                        rgba,
                    ),
                    axis=1,
                )
            )
            offset += wid + 17
    return batches


def baseframe(t):
    global data
    data = []
    i = next(j for j, q in enumerate(shots) if t < q["end"])
    s = shots[i]
    u = (t - s["start"]) / (s["end"] - s["start"])
    i = SCENES.index(s["scene"])

    q = smooth(u)
    scene(i, t, u, q)
    if i < 9:
        side = -1 if i in [3, 7, 8] else 1
        yaw = [
            -0.2 + 0.39 * q,
            0.45,
            -0.22,
            0.34 - 0.53 * q,
            0,
            2 * pi * smooth((u - 0.07) / 0.68),
            -0.25,
            0.26,
            -0.19,
        ][i]
        player(side, t, u, i, 0, yaw)
    else:
        gap = [
            2.44 - 1.57 * smooth((u - 0.41) / 0.59),
            0.87 - 0.291 * smooth(u * 1.62),
            0.579,
        ][i - 9]
        for side in [-1, 1]:
            turn = [0.54, 0.54 + 0.88 * smooth(u * 1.62), 1.42][i - 9]
            player(side, t, u, i, gap * side, -side * turn)
    bird = V([-0.86, 1.51 + q * 2, 0.98]) if i == 0 else V([1.6, 3.43, 1.56])
    # Follow the look, release on the vowel, settle each move before changing direction.
    e = smooth
    r = sin(pi * u)
    p = 0.20 * u + 0.8 * q
    x, y, d, angle, alt = [
        (0, 2.88, 4.93 + 0.38 * r, 0.21 - 0.374 * q, 0.05),
        (0, 1.08, 4.61 - 0.48 * p, 0.16 - 0.21 * p, 1.77 + 2.29 * q),
        (-0.1, 2.74, 7.98 - 1.05 * p, -0.24 + 0.36 * p, 0.42),
        (0, 2.14, 6.12 - 0.29 * p, 0.095 - 0.19 * q, 0.31),
        (0, 0.25, 1.87 + 0.14 * p, -0.16 + 0.29 * p, 1.09 + 0.59 * p),
        (0, 0.36, 5.05 - 1.05 * q, 0.16 - 0.23 * q, 4.6 + 2.18 * q),
        (0, 1.885, 4.64 + 0.19 * r, -0.13 + 0.22 * p, 0.14),
        (0, 2.67, 5.01 - 0.47 * p, 0.21 - 0.34 * p, 0.12),
        (0, 0.99, 6.31 - 0.49 * p, 0.165 - 0.29 * p, 0.34),
        (0, 1.29, 10.18 - 2.62 * q, -0.21 + 0.26 * q, 1.93 - 0.68 * q),
        (0, 1.43, 6.51 + 0.21 * r, -0.22 + 0.48 * p, 0.66),
        (0, 0.55, 6.1 - 5.73 * e(u * 2.11), 0.22 - 0.19 * p, 8.21 + 3.68 * e(u * 2.4)),
    ][i]
    if i in (2, 3, 6, 7):
        close = sin(pi * smooth((u - 0.02) / 0.86)) ** 2
        y += (2.18 - y) * 0.45 * close
        d -= {2: 0.14, 3: 0.46, 6: 0.16, 7: 0.14}[i] * close
    aim = V([x, y, 0.58 if i in (1, 4) else 0.0])
    eye = aim + V([d * sin(angle), alt, d * cos(angle)])
    z = norm(aim - eye)
    x = norm(np.cross(z, [0, 1, 0]))
    y = np.cross(x, z)
    bank = [
        0.016,
        0.026,
        -0.062,
        0.012,
        0.034,
        0.097,
        -0.044,
        0.029,
        0.032,
        -0.032,
        0.047,
        0.13,
    ][i] * sin(pi * 2 * u)
    cam = V([cos(bank) * x + sin(bank) * y, cos(bank) * y - sin(bank) * x, z])

    letters = verse(s, i, t, u)
    sky["cam"].write(cam.astype("f"))
    sky["t"].value = t
    f.use()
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
    proj[0, 2] += jitter / W
    proj[1, 2] += jitter / H
    prog["vp"].write((proj @ view).T.astype("f").tobytes())
    prog["eye"].value = tuple(eye)
    prog["bird"].value = tuple(bird)
    arr = np.concatenate([V(data, "f")] + letters)
    if arr.nbytes > buf.size:
        buf.orphan(arr.nbytes)
    buf.write(arr)
    light = norm(V([0.64 + 0.29 * sin(0.68 * t), 1.0, 0.64]))
    right = norm(np.cross(light, [0, 1, 0]))
    lightmat = I.copy()
    lightmat[:3, :3] = V([right / 5, np.cross(light, right) / 5, -light / 13])
    lightmat[:3, 3] = -lightmat[:3, :3] @ V([0, 1.4, 0])
    depthpr["lightmat"].write(lightmat.T.astype("f").tobytes())
    prog["lightmat"].write(lightmat.T.astype("f").tobytes())
    sf.use()
    sf.clear()
    caster.render(instances=len(data))
    f.use()
    shadow.use(3)

    vao.render(instances=len(arr))
    im = np.frombuffer(f.read(components=3), np.uint8).reshape(H, W, 3)[::-1].copy()
    small = cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    m = cv2.subtract(small[:, :, 0], 184)
    glow = cv2.merge(
        [m, cv2.convertScaleAbs(m, alpha=0.64), cv2.convertScaleAbs(m, alpha=0.29)]
    )
    for s in (2, 8):
        im = cv2.addWeighted(
            im, 1, cv2.resize(cv2.GaussianBlur(glow, (0, 0), s), (W, H)), 0.14, 0
        )

    return im


# Glide through adjoining sets while holding the exact word times.
def sample(t):
    frame = baseframe(t)
    for j, cut in enumerate(shots[1:]):
        dt = t - cut["start"]
        direction = cut.get("in", "cut")
        dur = 0.18
        if direction == "cut" or abs(dt) >= dur:
            continue
        axis = int(direction in ("left", "right"))
        sign = 1 if direction in ("left", "up") else -1
        # A fast directional pan, shutter open across the seam.
        k = (1 - abs(dt) / dur) ** 2.6
        offset = int(frame.shape[axis] * 0.50 * k)
        if offset:
            incoming = baseframe(cut["start"] + (0 if dt < 0 else -0.0001))
            left, right = (frame, incoming) if dt < 0 else (incoming, frame)
            if sign < 0:
                left, right = right, left
            lim = frame.shape[axis]
            start = offset if ((dt < 0) == (sign > 0)) else lim - offset
            frame = (
                np.concatenate((left[:, start:], right[:, :start]), axis=1)
                if axis
                else np.concatenate((left[start:], right[:start]), axis=0)
            )
            n = max(1, int(lim * 0.166 * k**0.55))
            size = (n, 1) if axis else (1, n)
            frame = cv2.blur(cv2.blur(frame, size), size)
    return frame


jitter = 0.0


def render(t):
    global jitter
    if opt.fps == 60:
        return sample(t)
    jitter = -0.49
    a = sample(max(0, t - 0.0049))
    jitter = 0.49
    b = sample(min(opt.seconds - 0.00001, t + 0.0049))
    return cv2.addWeighted(a, 0.5, b, 0.5, 0)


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
            f'{i+1:02}   {s["start"]:g}–{s["end"]:g}s\n{s["scene"]}',
            font=font,
        )
    board.save(opt.output)
else:
    n = round(opt.seconds * opt.fps)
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
            str(opt.fps),
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-crf",
            "17",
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
            if k % 90 == 0:
                print(k, flush=True)
            process.stdin.write(render(k / opt.fps).tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError("Encoding failed")
