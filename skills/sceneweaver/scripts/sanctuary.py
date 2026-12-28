"""Sceneweaver • Sanctuary Turntable. Full-frame 3D miniature, loop with optional stylus foley."""

import argparse, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("output", type=Path)
ap.add_argument("--seconds", type=float, default=54)
ap.add_argument("--width", type=int, default=1080)
ap.add_argument("--sheet", action="store_true")
ap.add_argument("--silent", action="store_true", help="Omit the stylus effect")
opt = ap.parse_args()
warm = True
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
f = c.simple_framebuffer((W, H), components=4)
f.use()
prog = c.program(
    vertex_shader="""#version 330
uniform vec3 framing; in vec3 v,n,base; in mat4 M; in float lit;
out vec3 P,N,C,L;out float e;
void main(){
 P=(M*vec4(v,1)).xyz; N=normalize(mat3(M)*n);C=base;e=lit; L=v;
 gl_Position=vec4((P.x-framing.x)/framing.z,(P.y*.768-P.z*.618-framing.y)/(framing.z*1.777778),-(P.z*.768+P.y*.64)/2400.,1.);
}""",
    fragment_shader="""#version 330
in vec3 P,N,C,L;in float e;out vec4 col;
uniform bool courtyard; uniform float sec;uniform vec2 res;uniform sampler2D letters;uniform float surface;uniform float travel,fade;uniform float spin; uniform vec2 car;
float noise(vec2 p){return fract(sin(dot(p,vec2(13.321,75.138)))*4231.17);}
void main(){
 vec3 light=vec3(357.,364.,-495.)-P;
 float k=max(dot(N,normalize(light)),0.);
 vec3 a=C*(vec3(.54,.42,.75)+vec3(.42,.36,.44)*max(N.y,0.)+vec3(.52,.45,.3)*k);
 a+=vec3(.08,.035,.12)*max(0.,-N.x);
 a+=vec3(.35,.28,.15)*k*exp(-length(light)*.005);
 a+=vec3(.21,.02,.085)*exp(-length(P-vec3(-130,140,-480))*.008);
 if(e>0.)a=C*e; if(surface==4. && e>1.2)a*=.08+.92*fade;
 if(e==-2.){
 float rad=length(P.xz);float ang=atan(P.z,P.x);
 float grooves=.48+.39*cos(rad*2.21+.43*sin(ang*3.-spin*3.))+.12*sin(rad*.81);
 float shine=pow(abs(cos(ang+.78+.046*sin(spin))),28.);
 float sheen=pow(abs(cos(ang-.63)),11.);
 float rain=noise(floor(vec2(ang*98.,rad*.31)));
 a=vec3(.016,.017,.047)+(.31+.69*grooves)*(vec3(.066,.089,.14)*shine+vec3(.074,.026,.069)*sheen+.017*grooves);
 if(mod(rad,52.)<2.)a*=1.5;
 float path=fract((ang-spin-1.12)/6.2831853);
 path+=floor((367.-rad)/268.-path+.5);
 float edge=abs(rad-367.+268.*path);
 float wake=smoothstep(-.001,.032,travel-path)*smoothstep(-.024,.004,path)*fade;
 float band=exp(-abs(rad-205.)*.016)*smoothstep(.1,.75,-sin(ang));
 float streak=pow(noise(floor(vec2((ang-spin)*93.,0.))),4.);
 a+=wake*band*(.2+.8*grooves)*streak*(.25+rain)*mix(vec3(.09,.41,.5),vec3(.74,.28,.17),rain);
 if(edge<39.){
 a+=wake*vec3(.05,.18,.15)*(.35+.65*grooves)*(.32+.68*rain);
 if(edge>36.)a+=wake*vec3(.37,.25,.12);
 if(edge<1.6&&cos(ang*52.-spin*52.)>.2)a+=wake*vec3(.53,.43,.31);
 }
 if(rad>457.)a+=vec3(.18,.09,.21)*(.36+shine);
 float da=atan(sin(ang-atan(car.y,car.x)),cos(ang-atan(car.y,car.x)));
 float dist=da*length(car);
 float side=abs(rad-length(car)+da*42.654);
 a+=vec3(1.,.52,.09)*fade*exp(-length(P.xz-car)*.029);
 a+=vec3(.008,.21,.12)*wake*exp(-edge*.04);
 a+=vec3(.96,.48,.09)*wake*step(.80,cos(ang*58.-spin*58.))*exp(-abs(edge-24.)*.58);
 a+=vec3(.38,.25,.12)*exp(-rad*.022);
 }
 if(e==-3.){
 float l=dot(N,normalize(vec3(-.4,.8,.6)));
 vec2 q=P.xy+P.z*.21;
 float cr=noise(floor(q/3.))*.095+.12*sin(q.y*.093+sin(q.x*.17))*cos(q.x*.062+sin(.078*q.y))+.12*noise(floor(q/17.));
 a=vec3(.99,.945,.808)*(.92+.20*l+cr);
 }
 if(e==-4.){float l=fract((atan(P.z,P.x)-spin)*40.74);a=vec3(.015,.095,.08)+step(.5,l)*vec3(.54,.34,.11);}
 if(e==-5.){a=vec3(.025,.125,.116)+vec3(.037,.02,.045)*sin(110.*L.x+sin(P.y*.017));}
 if(e==-6.){
 float board=floor(P.z/181.);
 float grain=.08*sin(.06*P.z+sin(.013*P.x)+.7*sin(.017*P.x+.04*P.z))+.13*noise(vec2(floor(P.z),floor(P.x*.02)))+.04*sin(P.z*1.32);
 a=vec3(.36,.18,.119)*(.68+grain+.08*sin(board))*smoothstep(0.,.022,fract(P.z/181.));
 a*=.4+.65*smoothstep(520.,760.,max(abs(P.x),abs(P.z)));
 a*=.33+.67*smoothstep(95.,227.,length((P.xz-vec2(344.,870.))*vec2(1.,1.1)));
 }
 if(e==-8.){
 a=mix(vec3(.34,.26,.58),vec3(.038,.09,.24),smoothstep(200.,1010.,P.y));
 a+=vec3(.8,.81,.75)*(1.-smoothstep(50.,53.,length(P.xy-vec2(211.,813.))));
 }
 if(e==-9.)a=vec3(.33,.17,.23)*(.62+.39*sin(P.x*.061+P.y*.001));
 if(courtyard){
   if(e==-8.){
     a=mix(vec3(.86,.34,.18),vec3(.012,.11,.19),smoothstep(200.,835.,P.y));
     float m=length(P.xy-vec2(-216.,658.));
     a+=vec3(.25,.21,.11)*exp(-m*.009)+vec3(1.,.88,.55)*(1.-smoothstep(62.,64.,m))*smoothstep(58.,61.,length(P.xy-vec2(-191.,679.)));
     a+=step(.985,noise(floor(P.xy/28.)))*(1.-smoothstep(.02,.09,length(fract(P.xy/28.)-.5)))*.88;
   }else if(e==-9.)a=vec3(.035,.235,.205)*(.8+.38*sin(P.x*.061+P.y*.001));
   else {
     a=vec3(a.r*.97+.05*a.g,a.g*1.04+.06*a.r,a.b*.70+.1*a.g);
     if(e==-2.)a+=vec3(.04,.32,.25)*exp(-abs(P.x+150.+P.z*.33)*.009)*smoothstep(-90.,440.,-P.z);
   }
 }
 if(e==-10.)a=C*(.36+max(0.,dot(N,normalize(vec3(-.54,.88,.34))))*.61)+vec3(.2,.08,.12)*pow(1.-abs(dot(N,vec3(0.,.62,.78))),2.);
 if(e==-5.)a+=vec3(.06,.025,.017);
 if(surface==0. && e!=-2.)a*=1.-.47*smoothstep(0.52,0.95,travel)*fade;
 a+=.024*(noise(floor(P.xy))-.5);
 if(e==0.)a*=.60; if(surface==3.)a*=vec3(.68,.62,.66); if(surface==2.)a*=vec3(.81,.75,.91);
 if(e==-5.)a*=.67;
 if(e==-4.)a*=.78;
 if(surface<2. && e>0. && e<1.1 && P.z>-415.)a*=1.18; if(e>0. && P.z < -416.)a*=.76;
 if(e!=-8.)a*=1.-.26*smoothstep(520.,690.,-P.z);
 vec2 st=vec2(gl_FragCoord.x/res.x,1.-gl_FragCoord.y/res.y);
 float idx=e==-2.?1.:(e==-3.?5.:(e==-4.?1.:(surface==3.&&e>0.?6.:surface)));
 float grid=texture(letters,vec2((st.x+idx)/7.,st.y)).r;
 a*=(e==-10.) ? (.92+.25*grid):(.87+.39*grid);col=vec4(a,1.);
}""",
)
prog["courtyard"].value = warm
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


def meshvs(sphere=False):
    vs = []

    def pos(i, j):
        u = 2 * pi * i / 128
        if sphere:
            b = (j / 24 - 0.5) * pi
            v = [cos(b) * cos(u), sin(b), cos(b) * sin(u)]
            return [a * 0.5 for a in v] + v
        return [0.5 * cos(u), j - 0.5, 0.5 * sin(u), cos(u), 0, sin(u)]

    for i in range(128):
        for j in range(24 if sphere else 1):
            for a, b in [(0, 0), (0, 1), (1, 1), (0, 0), (1, 1), (1, 0)]:
                vs.append(pos(i + a, j + b))
        if not sphere:
            for j in [0, 1]:
                for w in [pos(i, j), pos(i + 1, j), [0, j - 0.5, 0]]:
                    vs.append(w[:3] + [0, j * 2 - 1, 0])
    return c.vertex_array(
        prog,
        [
            (c.buffer(V(vs, "f")), "3f 3f", "v", "n"),
            (buf, "16f 3f 1f/i", "M", "base", "lit"),
        ],
    )


roundVA = meshvs()
sphereVA = meshvs(True)
pick = random.choice
rand = random.uniform
mid = "1e1934"
ink = "0c0b18"
rim = "44335a"
pink = "ff2785"
gold = "ffd596"
violet = "8561ae"


def cyl(x, y, z, w, h, q, e=0):
    B(x, y, z, w, h, w, q, e)


def draw(va, arr):
    if len(arr):
        buf.write(np.asarray(arr, "f"))
        va.render(instances=len(arr))


# Studio shelving, album spines and amplifier.
# Wall, window recess, dusk skyline
B(0, -166, 0, 2500, 42, 3600, mid, -6)
B(0, 560, -936, 3000, 2000, 55, "593659", -7)
B(0, 695, -894, 1140, 1050, 21, "172452", -8)
rng = random.Random(3)
if warm:
    # Staggered plaster terraces with railings, reservoirs and leafy courtyards.
    for i in range(9):
        x = (i - 4) * 122
        y = 315 + int(79 * sin(i * 1.95))
        B(
            x,
            (y + 160) / 2,
            -871,
            123,
            y - 160,
            16,
            ["53444b", "62463b", "224040"][i % 3],
            0.79,
        )
        B(x, y, -866, 125, 10, 16, "f4c78e", 0.87)
        for k in range(3):
            B(
                x + 35 * k - 35,
                y - 37,
                -858,
                17,
                36,
                6,
                "ffca72" if k == i % 3 else "362b34",
                0.85,
            )
        B(x + 11, y + 23, -870, 46, 40, 15, "302736")
        for k in range(8):
            B(x - 56 + k * 16, y + 12, -851, 4, 21, 3, "301829")
        B(x, y + 22, -851, 124, 4, 3, "301829")
        if i % 2 == 0:
            B(x - 32, y - 24, -848, 9, 198, 6, "302739")
            for k in range(8):
                B(
                    x - 32 + 36 * cos(k * 2.4),
                    y + 59 + 29 * sin(k * 2.4),
                    -846,
                    53,
                    45,
                    8,
                    "294e43" if k % 2 else "47705b",
                    0.74,
                )
else:
    for i in range(19):
        x = (i - 9) * 61
        h = rng.uniform(100, 510)
        B(x, 161 + h / 2, -872, 61, h, 14, "13152f", 0.89)
        if i % 5 == 0:
            B(x, 165 + h, -870, 5, 99, 6, "b7476c", 0.86)
        for a in [-17, 0, 17]:
            for j in range(int(h / 26)):
                if rng.random() < 0.54:
                    B(
                        x + a,
                        179 + j * 26,
                        -863,
                        7,
                        11,
                        2,
                        rng.choice(["758ab4", "ffc079", "62bed7"]),
                        rng.uniform(0.31, 0.97),
                    )
for x in [-565, -60, 555]:
    B(x, 714, -825, 31, 1090, 46, "201831")
for y in [192, 774, 1200]:
    B(0, y, -809, 1150, 29, 78, "1b1728")
B(0, 180, -800, 1320, 36, 256, "964d40")
for side in [-1, 1]:
    for j in range(19):
        x = side * (403 + 28 * j)
        B(
            x,
            714,
            -760 + 28 * sin(j * 1.54),
            32,
            1060,
            56,
            "413051" if j % 3 else "714366",
            -9,
        )
# wood edge, shelf and record spines
B(0, 4, -744, 1760, 339, 149, "28192c")
for x in range(-830, 830, 24):
    B(
        x,
        3,
        -651,
        21,
        267 + 36 * sin(x),
        66,
        pick(["48264b", "583658", "675478", "73414b", "392e59"]),
    )
    B(x, 70, -616, 18, 3, 3, "f6bb7a", 0.51)
B(0, -125, -630, 1730, 21, 42, "b67755")
# physical player
B(0, -82, 0, 1105, 117, 1090, "211833")
B(0, -23, 0, 1095, 14, 1084, "44354f", -5)
B(0, -82, 547, 1090, 84, 4, "141025")
for x in range(-457, 470, 8):
    B(x, -77, 551, 3, 45, 3, "35273f")
B(-72, 70, -532, 522, 169, 164, ink)
B(-72, 72, -449, 507, 135, 7, "362441")
for x in [-209, -59]:
    B(x, 78, -441, 134, 76, 9, "9f1d59", 1)
    for k in range(13):
        B(x - 55 + k * 9, 96, -434, 3, 10 + (k % 3) * 2, 3, "ff8696", 1.18)
for j in range(16):
    B(-255 + j * 20, 23, -441, 12, 5, 5, pink if j % 4 else gold, 1)
B(457, 152, -493, 8, 314, 8, "cf8c62")


# Metal tonearm, lifted over the platter.
def rod(p, q, width, col):
    a, b = V(p), V(q)
    v = b - a
    m = T(*((a + b) / 2)) @ R(atan2(v[0], v[2])) @ R(-asin(v[1] / np.linalg.norm(v)), 0)
    box(m, 0, 0, 0, width, width, np.linalg.norm(v), col)


# Pots and leaves.
for k in range(24):
    angle = k * 2.39
    h = rand(115, 273)
    p = T(-436, 108, -471) @ R(angle) @ R(rand(0.15, 0.97), 2)
    for j in range(6):
        box(
            p,
            0,
            h * (j + 0.5) / 6,
            0,
            7 + 30 * sin(pi * j / 6),
            h / 6 + 3,
            16,
            pick(["215868", "3e726e", "264859"]),
        )
# Foreground cassette, handwritten label stripe, two spools and a loose cable.
if warm:
    cloth = T(-289, -129, 865) @ R(0.21)
    box(cloth, 0, 0, 0, 408, 24, 306, "054339")
    for k in (-1, 1):
        for j in (0, 10):
            box(cloth, 0, 14, k * (139 - j), 378, 2, 4, "e9ab54", 0.64)
            box(cloth, k * (187 - j), 14, 0, 4, 2, 280, "e9ab54", 0.64)
    for j in range(40):
        a = j * pi / 20
        box(
            cloth @ T(117 * cos(a), 25, 78 * sin(a)) @ R(-a),
            0,
            0,
            0,
            17,
            17,
            14,
            "e3ad57" if j % 9 == 0 else "aa5132",
            0.77,
        )
    for j in range(26):
        a = j * 2.4
        box(
            cloth
            @ T(8 * sqrt(j) * cos(a), 22 + j * 1.09, 7 * sqrt(j) * sin(a))
            @ R(-a),
            0,
            0,
            0,
            26,
            6,
            15,
            "cb1946" if j % 2 else "f13d56",
            0.9,
        )
else:
    tape = T(-222, -122, 836) @ R(-0.18)
    box(tape, 0, 0, 0, 427, 33, 261, "090617")
    box(tape, 0, 18, 0, 407, 6, 246, "55415c")
    box(tape, 0, 22, -14, 391, 4, 188, "1c1531")
    for j, q in enumerate(["c74885", "df7959", "eeae66"]):
        box(tape, 0, 26, -86 + 14 * j, 368, 4, 13, q, 0.62)
    for x in [-105, 105]:
        for j in range(8):
            box(tape @ T(x, 28, 8) @ R(j * pi / 8), 0, 0, 0, 87, 4, 26, "907c9c")
            box(tape @ T(x, 31, 8) @ R(j * pi / 8), 0, 0, 0, 70, 4, 19, "090819")
        for j in range(6):
            box(tape @ T(x, 34, 8) @ R(j * pi / 3), 27, 0, 0, 11, 3, 8, "ad9eac")
    box(tape, 0, 28, 8, 98, 5, 47, "504066")
    box(tape, 0, 32, 8, 88, 4, 34, ink)
    for j in range(-3, 4):
        box(tape, j * 11, 36, 6, 2, 2, 15, "ffd09a", 0.6)
    # record cover beneath the tape
    sleeve = T(-396, -140, 922) @ R(0.19)
    box(sleeve, 0, 0, 0, 599, 9, 599, "1a1c40")
    for k in range(8):
        box(
            sleeve,
            0,
            6,
            -240 + k * 17,
            542,
            2,
            10,
            "eb9355" if k < 3 else "804167",
            0.56,
        )
    for k in range(19):
        box(sleeve @ R(k * pi / 19), 0, 7, 76, 21, 2, 235, "bb497a", 0.55)
B(0, -168, 1233, 1760, 65, 100, "77442f")
B(0, -342, 0, 4000, 42, 3600, "130f1e")
static = V(data, "f")
data = []
cyl(347, -129, 870, 296, 26, "482634")
cyl(347, -43, 870, 206, 175, "bc6550")
cyl(347, 44, 870, 207, 12, "ffc689")
cyl(347, 51, 870, 184, 5, "260e18")
cyl(347, 54, 870, 155, 4, "4b2416")
cyl(0, 2, 0, 973, 38, ink)
cyl(0, 23, 0, 961, 12, rim)
cyl(0, 34, 0, 947, 15, ink, -4)
cyl(0, 46, 0, 921, 12, ink, -2)
for x in [-423, 423]:
    cyl(x, 3, 444, 85, 33, ink)
    cyl(x, 21, 444, 75, 8, pink, 0.94)
    cyl(x, 30, 444, 64, 13, "553957")
cyl(-435, 36, -468, 147, 156, "453457")
cyl(-435, 112, -468, 160, 22, "815576")
for x in [-213, -105, 3]:
    cyl(x, 169, -537, 68, 21, "76577d")
    cyl(x, 221, -537, 46, 90, "e38532", 0.82)
    cyl(x, 267, -537, 36, 9, gold, 1.1)
for x in [62, 141]:
    box(T(x, 73, -428) @ R(pi / 2, 0), 0, 0, 0, 57, 29, 57, "776381")
cyl(457, 12, -493, 129, 42, ink)
cyl(457, 37, -493, 94, 9, rim)
cyl(469, 39, -305, 113, 115, "4d3963")
cyl(469, 106, -305, 88, 33, "957ca5")
cyl(469, 130, -305, 59, 15, "271639")
cyl(-425, 6, 444, 13, 4, pink, 1.3)

circular = V(data, "f")
data = []
B(457, 331, -493, 161, 161, 161, "ffffda", -3)
moon = V(data, "f")
data = []


def ease(a):
    return 0.5 - 0.5 * cos(pi * min(1, max(0, a)))


def skyline():
    rng = random.Random(8)
    # A pair of kerbs follows the same unwrapped angle as the car.
    for side in (1, -1):
        q = 0.012 if side == 1 else 0.036
        while q < (0.885 if side == 1 else 0.671):
            r = 367 - 268 * q + side * 66
            if warm:
                spacing = rng.uniform(64, 91)
                yield q, r, rng.uniform(37, 92), "ffce81", rng.choice(
                    ["efab67", "8bb297", "e3986e"]
                ), side, spacing * 0.77, rng.uniform(0.01, 0.052)
                q += spacing / (r * 2 * pi)
                continue
            spacing = rng.uniform(32, 49)
            h = rng.uniform(70, 250) + rng.choice([0, 0, 0, 62, 106])
            if side == 1 and q < 0.92:
                h *= 0.79
            yield q, r, h, rng.choice(
                ["ffe4b5", "ffe4b5", "6cfaff", "f55aa6", "ffca76"]
            ), rng.choice(
                ["181627", "13212b", "101722"]
            ), side, spacing * 0.815, rng.uniform(
                0, 0.026
            )
            q += spacing / (r * 2 * pi)


def make_screen():
    # Fixed glyph grid. Only light samples move, like a phosphor terminal.
    from PIL import ImageFont, Image, ImageDraw
    from shutil import which

    rng = np.random.default_rng(17)
    fontfile = (
        subprocess.check_output(["fc-match", "monospace", "-f", "%{file}"], text=True)
        if which("fc-match")
        else "DejaVuSansMono.ttf"
    )
    font = ImageFont.truetype(fontfile, 14)
    tiles = []
    for vocabulary in (
        "sleeve stereo echo velvet",
        "vinyl groove spin",
        "marble arch light",
        "jali arch flower" if warm else "tower brick city",
        "rose wick glow" if warm else "drive wheels night",
        "moon dusk amber" if warm else "moon halo lunar",
        "brass wick light" if warm else "neon glow light",
    ):
        atlas = Image.new("L", (1080, 1920))
        brush = ImageDraw.Draw(atlas)
        for y0 in range(0, 1920, 16):
            line = " ".join(rng.choice(vocabulary.split(), 35))
            brush.text((-int(rng.integers(0, 52)), y0 - 1), line, 255, font=font)
        tiles.append(np.asarray(atlas))
    # Pack the seven material alphabets side by side for compact GPUs.
    atlas = c.texture((7560, 1920), 1, np.hstack(tiles).tobytes())
    atlas.build_mipmaps()
    atlas.use(0)
    prog["res"].value = (W, H)
    prog["letters"].value = 0
    screen = cv2.resize(tiles[0], (W, H), interpolation=cv2.INTER_AREA)
    y, x = np.ogrid[-1 : 1 : complex(H), -1 : 1 : complex(W)]
    shade = np.clip(1.12 - 0.29 * x * x - 0.49 * y * y, 0.24, 1.05)
    shade *= 1 + 0.04 * np.cos(y * 1919 * pi / 3)
    clear = np.exp(-((((x + 0.08) / 0.79) ** 2 + ((y - 0.055) / 0.287) ** 2) ** 3))
    tex = ((0.90 + screen / 640.0) * (1 - clear) + 1.04 * clear) * shade + rng.normal(
        0, 0.036, (H, W)
    )
    return (
        atlas,
        cv2.merge([tex.astype("f")] * 3),
        cv2.merge(
            [
                np.clip(
                    (screen * (0.039 - 0.039 * clear) + 3) * shade * k, 0, 255
                ).astype("uint8")
                for k in [0.73, 0.62, 1.21]
            ]
        ),
    )


atlas, screen, inklight = make_screen()
ambient = cv2.GaussianBlur(screen, (0, 0), 7) * 0.99


def finish(im):
    under = cv2.resize(im, (max(1, W // 7), H // 8), interpolation=cv2.INTER_AREA)
    base = cv2.addWeighted(im, 0.86, cv2.resize(under, (W, H)), 0.24, 0)
    bloom = cv2.subtract(under, (39, 39, 39, 0))
    for radius, gain in [(1.48, 0.69), (4.65, 0.63), (10.5, 0.37)]:
        base = cv2.addWeighted(
            base,
            1,
            cv2.resize(cv2.GaussianBlur(bloom, (0, 0), radius * W / 1080), (W, H)),
            gain * (0.19 if warm else 1),
            0,
        )
    textured = cv2.multiply(base, screen, dtype=cv2.CV_8U)
    return cv2.add(textured, inklight)


lots = list(skyline())


def travel_at(z):
    return z - 0.63 * sin(2 * pi * z) / (2 * pi)


def reached(q):
    lo, hi = 0.0, 1.0
    for _ in range(22):
        mid = (lo + hi) * 0.5
        if travel_at(mid) < q:
            lo = mid
        else:
            hi = mid
    return 3 + 36 * hi


births = [
    max(6.8, reached(q) + 0.68) + (1.4 if side < 0 else 0)
    for q, _, _, _, _, side, _, _ in lots
]


def action(s, u):
    global data
    grip = ease((s - 0.63) / 0.30) - ease((s - 3.07) / 0.45)
    lift = ease((s - 0.91) / 0.44) - ease((s - 2.46) / 0.54)
    swing = ease((s - 1.26) / 1.05)
    angle = 0.454 * (1 - swing) - 0.156 * u
    pivot = T(469, 118, -305) @ R(angle) @ R(-0.178 * lift, 0)

    def point(x, y, z):
        return (pivot @ V([x, y, z, 1]))[:3]

    data = []
    rod(point(0, 0, 0), point(-129, 4, 439), 16, "ac8ca7")
    rod(point(2, 10, 0), point(-127, 14, 439), 5, "fff9de")
    rod(point(-129, 4, 439), point(-215, 1, 545), 16, "d7bece")
    head = pivot @ T(-215, -9, 545) @ R(-0.72)
    box(head, 0, 0, 0, 47, 27, 87, "493052")
    box(head, 0, 11, 0, 48, 9, 89, "ecd5b1")
    box(head, 0, 0, 36, 45, 19, 16, "cc3f48", 0.97)
    box(head, 0, -35, 32, 4, 44, 4, "ffd68b")
    box(head, 41, 11, 7, 58, 7, 12, "ffc56b", 1.05)
    pad = (head @ V([57, 11, 7, 1]))[:3]
    B(486, 35, 238, 52, 101, 55, "302341")
    for j in range(2):
        B(492 + j * 23, 7, 360, 12, 12, 20, "ff5e38" if s < 3 else "61efb3", 1.1)
    # damped VU needles
    for j in range(2):
        strength = (sin(11 * s + j) + sin(16 * s + 0.3 * j)) * 0.16 * ease((s - 3) * 4)
        needle = T(-209 + j * 150, 47, -431) @ R(
            0.68 - 0.91 * ease((s - 3) * 5) + strength, 2
        )
        box(needle, 0, 25, 0, 4, 54, 3, "160519")
    # festoon
    for k in range(25):

        def hook(k):
            return [-741 + k * 62, 1010 - 143 * abs(sin(k * pi / 12)), -709]

        if k < 24:
            rod(hook(k), hook(k + 1), 6, "120f1a")
        x, y, z = hook(k)
        B(x, y - 16, z, 10, 34, 9, "31121f")
    # rain on the pane
    for j in range(0 if warm else 139):
        x = sin(j * 132.364) * 425
        y = 221 + 816 * ((j * 0.618 - s / opt.seconds * (2 + j % 6)) % 1)
        B(x, y, -847, 1.8, 4 + 19 * (0.5 + 0.5 * cos(j)), 1, "7ea4db", 0.54)
    draw(vao, data)
    data = []
    for j in range(25):
        x, y, z = hook(j)
        B(x, y - 38, z, 19, 26, 20, "ffba61", 1.5)
    for i in range(13):
        a = 2 * pi * i / 13
        B(428 + 143 * cos(a), -46 + 69 * sin(a), 870, 32, 34, 34, "a66055")
    draw(sphereVA, data)
    data = []
    if s > 4.42:
        return
    return pad


hand = c.program(
    vertex_shader="""#version 330
void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}""",
    fragment_shader=Path(__file__).with_name("hand.glsl").read_text(),
)
handVA = c.vertex_array(hand, [])


def gesture(pad, s, zoom):
    if pad is None:
        return
    enter = 1 - ease((s - 0.03) / 0.77)
    leave = ease((s - 3.28) / 1.08)
    rest = enter + leave
    scale = W / (2 * (663 - 298 * zoom))
    x, y, z = pad
    px = W * 0.5 + scale * (x + 497 * rest - 290 * zoom + 19)
    py = H * 0.5 + scale * (
        0.768 * y
        - 0.618 * z
        - 117
        + 151 * zoom
        + 72 * rest
        + 72 * ease((s - 3.27) / 0.63)
    )
    if px > W + 55 * scale:
        return
    hand["anchor"].value = (px, py)
    hand["scale"].value = scale * 1.04
    hand["gap"].value = 1 - ease((s - 0.60) / 0.25) + ease((s - 3.06) / 0.32)
    hand["turn"].value = radians(
        9 + 5 * sin(pi * ease((s - 1.08) / 1.50)) - 6 * enter + 6 * leave
    )
    c.disable(gl.DEPTH_TEST)
    handVA.render(vertices=3)
    c.enable(gl.DEPTH_TEST)


def render(raw):
    global data
    s = raw * opt.seconds
    u = max(0.0, (s - 3.0) / (opt.seconds - 3.0))
    zoom = (
        (0.72 if warm else 0.88)
        * ease(s / (2.1 if warm else 1.55))
        * (1 - ease((s - 3.04) / (3.7 if warm else 2.54)))
    )

    # Normalise all reveal beats to the time after the needle lands.
    def beat(start, end):
        return ease((u * 51 - start + 3) / (end - start))

    push = 0.32 * beat(7, 18) + 0.68 * beat(20, 38) - beat(45, 53.6)
    prog["framing"].value = (
        290 * zoom - 19 + 19 * push,
        117 - 151 * zoom - 9 * push,
        663 - 298 * zoom - 281 * push,
    )
    # One slow revolution. The first few seconds belong to the wick.
    z = min(1, u * 51 / 36)
    progress = travel_at(z)
    travel = progress
    carang = 1.12 + 0.57 * sin(pi * progress) ** 2 + 0.11 * sin(2 * pi * progress)
    spin = carang - 1.12 - travel * 2 * pi
    rad = 367 - 268 * travel
    car = [rad * cos(carang), rad * sin(carang)]
    fade = beat(3, 5.6) * (1 - beat(45, 52))
    prog["travel"].value = travel
    prog["fade"].value = fade
    prog["surface"].value = 0.0
    prog["car"].value = tuple(car)
    prog["spin"].value = spin
    f.clear(0.043, 0.03, 0.09)
    c.enable(gl.DEPTH_TEST)
    draw(vao, static)
    draw(roundVA, circular)
    draw(sphereVA, moon)
    data = []
    # A submerged sanctuary rises in answer to the travelling lamp.
    rise = beat(19, 33) * (1 - beat(46, 53))
    yaw = -spin - 0.16 * sin(pi * u) ** 2
    base = (
        T(0, 52, 0)
        @ R(yaw)
        @ np.diag(
            [
                0.43 + 0.81 * beat(16, 24) * (1 - beat(47, 53)),
                max(0.0001, rise) * 1.29,
                0.43 + 0.81 * beat(16, 24) * (1 - beat(47, 53)),
                1.0,
            ]
        )
    )
    dome = (
        base
        @ T(0, 116, 0)
        @ np.diag([1.0, 0.005 + 0.995 * beat(27, 36), 1.0, 1.0])
        @ T(0, -116, 0)
    )
    prog["surface"].value = 2.0
    for y, w, h, col, e in [
        (3, 157, 6, "b67b31", 0.66),
        (9, 145, 7, "fff0c7", 0.8),
        (16, 134, 8, "0d8473", 0.75),
        (90, 141, 8, "ffe4b6", 0.91),
        (97, 134, 6, "be8a4a", 0.92),
        (105, 107, 12, "0f8578", 0.81),
        (114, 101, 6, "ffcf6e", 1.0),
    ]:
        box(base, 0, y, 0, w, h, w, col, e)
    draw(roundVA, data)
    data = []
    if rise > 0.001:
        box(dome, 0, 126, 0, 101, 89, 101, "fff3cd", 0.84)
        box(dome, 0, 183, 0, 10, 13, 10, "ffb837", 1.1)
        draw(sphereVA, data)
        data = []
        for j in range(24):
            a = j * pi / 12
            p = dome @ R(a)
            for k in range(8):
                th = (k + 0.5) * pi / 16
                box(
                    p @ T(0, 126 + 45 * sin(th), 51 * cos(th)) @ R(-th, 0),
                    0,
                    0,
                    0,
                    1.6,
                    10,
                    1.8,
                    "dda65b",
                    0.9,
                )
        box(dome, 0, 177, 0, 3.5, 57, 3.5, "ffbb42", 1.19)
        for j in range(8):
            p = base @ R(pi * j / 4) @ T(0, 0, 51)
            box(p, 0, 53, 0, 43, 68, 5, "0a4b46", 0.84)
            for k in [-1, 1]:
                box(p, k * 20, 54, 4, 5, 70, 8, "fff5cc", 0.94)
                for v in range(7):
                    box(
                        p,
                        k * (16 - v * 2.45),
                        66 + v * 2.48,
                        4,
                        5,
                        5,
                        7,
                        "fbd991",
                        1.03,
                    )
            for k in range(5):
                box(
                    p,
                    (k - 2) * 5.3,
                    41,
                    3,
                    2.6,
                    39,
                    2,
                    "ffcb62",
                    0.85 + 0.49 * beat(30 + j * 0.62, 34 + j * 0.62),
                )
            for k in range(5):
                box(p, 0, 27 + 7 * k, 5, 26, 2.2, 2, "4c4233", 0.73)
    draw(vao, data)
    data = []
    prog["surface"].value = 3.0
    for j, (q, r, h, light, col, side, w, lag) in enumerate(lots):
        age = travel - q
        birth = births[j]
        amp = beat(birth, birth + 5.6) * (1 - beat(43 + q * 4, 49 + q * 4))
        kindle = beat(birth + 3.3, birth + 7.6)
        if amp < 0.002:
            continue
        ang = 1.12 + q * 2 * pi + spin
        p = R(-ang) @ T(r, 52, 0) @ R(-atan2(42.654, r))
        ht = amp * (0.76 + 0.13 * cos(j * 2.4))
        if j % 5 == 0:
            for y, width, hh, col in [
                (44, 22, 88, "ead4ad"),
                (91, 33, 9, "b58c42"),
                (108, 18, 28, "0e665e"),
                (124, 27, 5, "ffdb89"),
                (133, 15, 14, "ffd988"),
                (146, 3, 18, "f4ab46"),
            ]:
                box(p, 0, y * ht, 0, width, hh * ht, width, col, 0.82)
            for k in (-1, 1):
                box(p, k * 10, 107 * ht, 0, 4, 21 * ht, 7, "ffb52a", 1.38)
        else:
            arch = p @ np.diag([1.0, ht * (0.76 + h / 260), w / 46, 1.0])
            for k in (-1, 1):
                box(arch, 0, 31, k * 20, 15, 62, 7, "f3d9b1", 0.78)
                box(arch, 0, 8, k * 20, 21, 14, 11, "a44536", 0.88)
                for v in range(6):
                    box(
                        arch,
                        0,
                        49 + v * 3,
                        k * (17 - v * 3.1),
                        15,
                        4.8,
                        5,
                        "ffcb7a",
                        0.93,
                    )
            box(arch, 0, 69, 0, 21, 5, 48, "127464", 0.91)
            box(arch, 0, 74, 0, 23, 4, 49, "ffcd73", 0.95)
            box(arch, 0, 53, 0, 2, 25, 2, "995927", 0.85)
            box(
                arch,
                0,
                36,
                0,
                9,
                15,
                9,
                "ffb02e",
                0.17 + kindle * (1.3 + 0.08 * sin(j + s * 2)),
            )
    for k in range(90):
        q = k / 90
        v = ease((travel - q) / 0.067) * fade
        if v < 0.01:
            continue
        ang = 1.12 + q * 2 * pi + spin
        p = R(-ang) @ T(367 - 268 * q, 52, 0)
        for sign in (-1, 1):
            box(p, sign * 31, 4 * v, 0, 6 * v, 8 * v, 6 * v, "ffb032", 1.42)
        box(
            p @ R(k * 2.4),
            0,
            3,
            0,
            11 * v,
            4 * v,
            6 * v,
            "ff2758" if k % 2 else "b60b31",
            1.03,
        )
    draw(vao, data)
    data = []
    prog["surface"].value = 4.0
    arrival = beat(35, 41.5)
    v = beat(3, 5.2) * (1 - beat(41.5, 45))
    # A halo made from the points of light in the arcade. Let the finial hold the flame.
    for j in range(144):
        a = j * pi / 72
        level = beat(34.8 + 2.25 * (1 - cos(a)), 39.9 + 2.25 * (1 - cos(a))) * (
            1 - beat(45, 50)
        )
        if level < 0.01:
            continue
        p = T(0, 174, -145) @ R(a, 2)
        r = 177 + 14 * cos(a * 12)
        h = (11 + 28 * (0.5 + 0.5 * cos(a * 12)) ** 2) * level
        box(p, 0, r + h / 2, 0, 2.75 * level, h, 2, "ffb234", 1.05)
        box(p, 0, 150, 0, 3 * level, 3 * level, 3, "ffd481", 1.42)
        if j % 3 == 0:
            box(p, 0, r + h + 6, 0, 5 * level, 5 * level, 4, "ffe591", 1.44)
    for j in range(32):
        a = j * pi / 16
        w = beat(38, 42) * (1 - beat(45.5, 49.5))
        if w > 0.001:
            p = T(0, 290, -220) @ R(a, 2)
            box(p, 0, 276, 0, 1.5 * w, 11 * w, 2, "f8ba46", 1.0)

    car = [c * (1 - arrival) for c in car]
    if v > 0.001:
        p = (
            T(
                car[0],
                52 + 2 * sin(3 * s) + 263 * arrival + 102 * sin(pi * arrival),
                car[1],
            )
            @ R(-carang)
            @ np.diag([v, v, v, 1.0])
        )
        for j in range(12):
            petal = p @ R(j * pi / 6)
            box(
                petal @ R(-0.42, 0),
                0,
                4,
                17,
                12,
                7,
                24,
                "e71240" if j % 2 else "ff5861",
                1.12,
            )
        for h, d in [(6, 28), (12, 38), (16, 41)]:
            box(p, 0, h, 0, d, 6, d, "fca733", 1.07)
        for j in range(7):
            box(
                p,
                4 * sin(j * 0.5 + s * 4) * j / 6,
                21 + 4 * j,
                0,
                16 - 2 * j,
                6,
                16 - 2 * j,
                "fff3aa" if j < 4 else "ff961b",
                1.7,
            )
    for j in range(108):
        a = j * 2.4 + spin + s * 0.073
        k = (s * 0.072 + j * 0.618) % 1
        r = 84 + 312 * ((j * 0.734) % 1)
        w = (2 + 3 * sin(pi * k)) * sin(pi * k) * fade * beat(15, 37)
        if w > 0.25:
            box(
                T(r * cos(a), 55 + 505 * k, r * sin(a)) @ R(a, 2),
                0,
                0,
                0,
                w,
                1.53 * w,
                w,
                "ff9e42" if j % 4 else "ef174f",
                1.31,
            )
    draw(vao, data)
    gesture(action(s, u), s, zoom)
    rgba = np.frombuffer(f.read(components=4), np.uint8).reshape(H, W, 4)[::-1].copy()
    im = cv2.cvtColor(rgba, cv2.COLOR_RGBA2RGB)
    result = finish(im)
    if s < 4.45:
        mask = cv2.compare(rgba[:, :, 3], 118, cv2.CMP_EQ)
        soft = cv2.GaussianBlur(mask, (0, 0), max(1, W / 112))
        shade = cv2.warpAffine(soft, np.float32([[1, 0, 5], [0, 1, -12]]), (W, H))
        result = cv2.multiply(
            result, cv2.merge([1 - shade.astype("f") * 0.00148] * 3), dtype=cv2.CV_8U
        )
        clean = cv2.multiply(im, ambient, dtype=cv2.CV_8U)
        cv2.copyTo(clean, mask, result)
    # Return to the original room.
    if u > 0.957:
        result = cv2.addWeighted(
            result,
            1 - ease((u - 0.957) / 0.043),
            opening(),
            ease((u - 0.957) / 0.043),
            0,
        )
    return result


@lru_cache(None)
def opening():
    return render(0.0)


if opt.sheet:
    tiles = [render(k / 54) for k in [0, 3, 6, 11, 16, 22, 28, 34, 38, 42, 46, 51]]
    if not cv2.imwrite(
        str(opt.output),
        np.vstack([np.hstack(tiles[j : j + 4]) for j in [0, 4, 8]])[:, :, ::-1],
    ):
        raise IOError(opt.output)
else:
    n = round(opt.seconds * 24)
    import tempfile

    scratch = tempfile.TemporaryDirectory()
    audio = ["-an"]
    if not opt.silent:
        from needle import contact

        wav = Path(scratch.name) / "drop.wav"
        contact(wav, n)
        audio = ["-i", str(wav), "-c:a", "aac", "-b:a", "160k"]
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
            *audio,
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
