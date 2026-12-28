"""Sceneweaver • Midnight Turntable. Full-frame 3D miniature, loop with optional stylus foley."""

import argparse, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("output", type=Path)
ap.add_argument("--seconds", type=float, default=54)
ap.add_argument("--width", type=int, default=1080)
ap.add_argument("--sheet", action="store_true")
ap.add_argument("--silent", action="store_true", help="Omit the stylus effect")
ap.add_argument(
    "--world",
    choices=("neon", "courtyard"),
    default="neon",
    help="Art direction chosen for the song, see directing.md",
)
opt = ap.parse_args()
warm = opt.world == "courtyard"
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
 float wake=smoothstep(-.017,.026,travel-path)*smoothstep(-.024,.004,path)*fade;
 float band=exp(-abs(rad-205.)*.016)*smoothstep(.1,.75,-sin(ang));
 float streak=pow(noise(floor(vec2((ang-spin)*93.,0.))),4.);
 a+=wake*band*(.2+.8*grooves)*streak*(.25+rain)*mix(vec3(.09,.41,.5),vec3(.74,.28,.17),rain);
 if(edge<39.){
 a+=wake*vec3(.46,.32,.18)*(.35+.65*grooves)*(.32+.68*rain);
 if(edge>36.)a+=wake*vec3(.37,.25,.12);
 if(edge<1.6&&cos(ang*52.-spin*52.)>.2)a+=wake*vec3(.53,.43,.31);
 }
 if(rad>457.)a+=vec3(.18,.09,.21)*(.36+shine);
 float da=atan(sin(ang-atan(car.y,car.x)),cos(ang-atan(car.y,car.x)));
 float dist=da*length(car);
 float side=abs(rad-length(car)+da*42.654);
 if(dist>20.)a+=vec3(1.,.73,.39)*fade*1.62*exp(-dist*.010)*exp(-pow(side/(13.+dist*.21),2.))*(.55+.7*rain);
 if(dist<0.)a+=vec3(1.,.008,.055)*fade*exp(dist*.019-side*.054);
 a+=vec3(.38,.25,.12)*exp(-rad*.022);
 }
 if(e==-3.){
 float l=dot(N,normalize(vec3(-.4,.8,.6)));
 vec2 q=P.xy+P.z*.21;
 float cr=noise(floor(q/3.))*.095+.12*sin(q.y*.093+sin(q.x*.17))*cos(q.x*.062+sin(.078*q.y))+.12*noise(floor(q/17.));
 a=vec3(.99,.945,.808)*(.92+.20*l+cr);
 }
 if(e==-4.){float l=fract((atan(P.z,P.x)-spin)*40.74);a=vec3(.095,.04,.15)+step(.5,l)*vec3(.4,.11,.29);}
 if(e==-5.){a=vec3(.077,.045,.113)+vec3(.037,.02,.045)*sin(110.*L.x+sin(P.y*.017));}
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
     a=mix(vec3(1.,.67,.32),vec3(.24,.38,.45),smoothstep(360.,1020.,P.y));
     a+=vec3(.46,.36,.18)*(1.-smoothstep(57.,61.,length(P.xy-vec2(-194.,680.))));
   }else if(e==-9.) a=vec3(.19,.36,.32)*(.8+.38*sin(P.x*.061+P.y*.001));
   else {
     a=vec3(a.r*1.07+.08*a.b,a.g*.97+.18*a.r,a.b*.53+.18*a.g);
     a+=vec3(.27,.15,.042)*exp(-length(P-vec3(-194.,500.,-660.))*.0025);
     if(e==-2.)a+=vec3(.23,.13,.042)*exp(-abs(P.x+150.+P.z*.33)*.009)*smoothstep(-90.,440.,-P.z);
   }
 }
 if(e==-10.)a=C*(.36+max(0.,dot(N,normalize(vec3(-.54,.88,.34))))*.61)+vec3(.2,.08,.12)*pow(1.-abs(dot(N,vec3(0.,.62,.78))),2.);
 if(e==-5.)a+=vec3(.06,.025,.017);
 a+=.024*(noise(floor(P.xy))-.5);
 if(e==0.)a*=.60;
 if(e==-5.)a*=.67;
 if(e==-4.)a*=.78;
 if(e>0. && e<1.1 && P.z>-415.)a*=1.18; if(e>0. && P.z < -416.)a*=.76;
 if(e!=-8.)a*=1.-.26*smoothstep(520.,690.,-P.z);
 vec2 st=vec2(gl_FragCoord.x/res.x,1.-gl_FragCoord.y/res.y);
 float idx=e==-2.?1.:(e==-3.?5.:(e==-4.?1.:(surface==3.&&e>0.?6.:surface)));
 float grid=texture(letters,vec2((st.x+idx)/7.,st.y)).r;
 a*=(e==-10.) ? (.92+.25*grid):(.84+.65*grid);col=vec4(a,1.);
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
            ["ac6542", "ca9462", "477573"][i % 3],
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
    # Open sketchbook, folded corners, ink lines and a pencil.
    book = T(-268, -121, 871) @ R(0.19)
    for sign in (-1, 1):
        page = book @ R(sign * 0.045, 2)
        box(page, sign * 128, 0, 0, 259, 25, 336, "22554d")
        box(page, sign * 124, 17, 0, 246, 13, 318, "fed9a3", 0.49)
        for k in range(10):
            box(
                page, sign * 124, 25, -118 + k * 24, 143 + (k * 47) % 60, 2, 3, "845042"
            )
    box(book @ R(-0.49), 116, 39, 12, 13, 11, 244, "ffa539", 0.92)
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
    cyl(x, 221, -537, 46, 90, "d13277", 0.82)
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
        while q < (0.88 if side == 1 else 0.66):
            r = 367 - 268 * q + side * 66
            if warm:
                spacing = rng.uniform(58, 90)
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
        "home porch amber",
        "leaf tile shade" if warm else "tower brick city",
        "lane wheels dusk" if warm else "drive wheels night",
        "sun dusk amber" if warm else "moon halo lunar",
        "porch wick light" if warm else "neon glow light",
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
            gain * (0.49 if warm else 1),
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
    for j in range(35 if warm else 139):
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
    prog["framing"].value = (290 * zoom - 19, 117 - 151 * zoom, 663 - 298 * zoom)
    # One revolution, with a separate hold for the arrival.
    progress = travel_at(min(1.0, u * 51 / 36))
    travel = progress
    carang = 1.12 + 0.68 * sin(pi * progress) ** 2 + 0.09 * sin(2 * pi * progress)
    spin = carang - 1.12 - travel * 2 * pi
    rad = 367 - 268 * travel
    car = [rad * cos(carang), rad * sin(carang)]
    fade = ease(u * 51 / 1.8) * (1 - ease((u - 0.815) / 0.119))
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
    # Cabin with a pitched terracotta roof.
    home = R(-spin + 0.65) @ T(0, 18, 0) @ np.diag([0.76, 0.76, 0.76, 1])
    box(home, 0, 92, 0, 94, 72, 81, "985046")
    for k in range(10):
        box(home, 0, 131 + k * 4, 0, 118 - k * 11, 5, 103, "87392c")
    box(home, 29, 161, -14, 12, 46, 13, "994d49")
    for i in [-1, 1]:
        box(home, 0, 84, 42 * i, 22, 55, 4, "602737")
        for x in [-31, 31]:
            box(home, x, 97, 42 * i, 17, 22, 4, gold, 0.95)
        for z in [-18, 18]:
            box(home, 48 * i, 97, z, 18, 22, 21, gold, 0.93)
    prog["surface"].value = 2.0
    draw(vao, data)
    data = []
    prog["surface"].value = 3.0
    for j, (q, r, h, light, col, side, w, lag) in enumerate(lots):
        angle = 1.12 + q * 2 * pi + spin
        age = 3 + 51 * u - births[j]
        foundation = ease(age / 3.1)
        if foundation < 0.001:
            continue
        # Street level first. Taller floors follow at individual speeds.
        up = ease((age - 0.92 - lag * 12) / (4.4 + h * 0.006))
        down = 1 - ease((3 + 51 * u - 44 - 3 * q) / 5.3)
        lights = 1 - ease((3 + 51 * u - 43 - 3 * q) / 4.7)
        back = ease((0.39 - sin(angle)) * 0.85)
        clearance = 1 - 0.91 * ease((cos(angle) - 0.48) * 2.4)
        crown = 0.56 + 0.44 * ease((u - 0.235 - (j % 9) * 0.026) / 0.22)
        height = (22 * foundation + up * (6 + h * back * clearance * crown)) * down
        if height < 0.6:
            continue
        pose = R(-angle) @ T(r, 52, 0) @ R(-atan2(42.654, r))
        lit = lights * ease((age - 1.1) / 3.4)
        if warm:
            # A garden tree or a low tiled home. Let the foliage open after the trunk.
            a = height
            if j % 3 != 1:
                box(pose, 0, a * 0.36, 0, 6, a * 0.72, 6, "735038")
                for k in range(7):
                    size = min(32, a * 0.48) * (1 - 0.05 * k)
                    box(
                        pose,
                        12 * cos(k * 2.4),
                        a * (0.63 + 0.056 * k),
                        13 * sin(k * 2.4),
                        size,
                        size * 0.93,
                        size,
                        ["528759", "a7ab52", "38786a"][k % 3],
                        0.65,
                    )
            else:
                box(pose, 0, a * 0.38, 0, 38, a * 0.76, w, col, 0.51)
                for k in range(6):
                    box(
                        pose,
                        0,
                        a * (0.77 + k * 0.043),
                        0,
                        46 - 7 * k,
                        a * 0.05,
                        w + 5,
                        "bc502e",
                        0.61,
                    )
                for k in (-1, 1):
                    box(
                        pose,
                        0,
                        a * 0.42,
                        k * w * 0.24,
                        39,
                        min(15, a * 0.28),
                        9,
                        light,
                        0.02 + lit * 0.82,
                    )
                    box(
                        pose,
                        k * 10,
                        a * 0.42,
                        0,
                        8,
                        min(14, a * 0.24),
                        w + 1,
                        light,
                        0.02 + lit * 0.78,
                    )
            continue
        box(pose, 0, height * 0.5, 0, 38, height, w, col)
        box(pose, 0, height, 0, 39, 1.5, w + 1, "403746")
        if height > 8:
            box(pose, 0, height + 1.2, 0, 18, 2.4, w * 0.46, ink)
            box(
                pose,
                -side * 19.3,
                height - 3,
                0,
                1.35,
                2.5,
                w * 0.88,
                "ffd699",
                0.001 + lit * 1.09,
            )
        if height > 45 and j % 3 == 0:
            spire = 27 * ease((height - 45) / 42)
            box(pose, 0, height + spire / 2, 0, 1.5, spire, 1.5, rim)
            box(
                pose,
                0,
                height + spire,
                0,
                3,
                3,
                3,
                pink,
                0.001 + lit * 1.34 * ease(spire / 10),
            )
        if height > 60 and j % 5 == 0:
            box(
                pose,
                18,
                height * 0.48,
                w * 0.4,
                4,
                height * 0.9,
                2.8,
                light,
                0.001 + lit * ease((height - 60) / 28),
            )
        # Anchor windows to the ground. Light each floor only after it clears the roofline.
        for k in range(1, int((height - 1) / 10) + 1):
            y = k * 10 - 3
            fader = lit * ease((height - y - 2) / 8)
            if fader < 0.01:
                continue
            for l in (-1, 0, 1):
                key = (k * 17 + l * 13 + j * 7) % 11
                if key < 4:
                    continue
                bulb = light if key < 9 and k > 1 else "ffe1a6"
                box(pose, 0, y, l * w * 0.28, 39, 4.6, w * 0.115, bulb, fader * 1.15)
                box(pose, l * 11, y, 0, 4, 4.4, w + 1, bulb, fader * 1.1)
    for k in range(72):
        q = k / 72
        level = ease((travel - q) / 0.045) * fade
        if level < 0.004:
            continue
        p = R(-1.12 - q * 2 * pi - spin) @ T(367 - 268 * q + 39, 52, 0)
        box(p, 0, 8 * level, 0, 1.6, 16 * level, 1.6, "a5808c")
        box(p, 0, 16 * level, 0, 4, 4, 4, gold, level * 1.26)
    draw(vao, data)
    data = []
    prog["surface"].value = 4.0
    # Cream coupe, rear lamps and pools of light.
    p = (
        T(car[0], 52, car[1])
        @ R(-carang - atan2(42.654, rad))
        @ np.diag([0.86, 0.90, 0.86, 1])
    )
    for i in [-1, 1]:
        for j in [-1, 1]:
            box(p, i * 17, 8, j * 21, 9, 16, 13, ink)
            box(p, i * 15, 17, j * 37, 10, 6, 4, "ff204c" if j < 0 else "fffed7", 1.45)
    box(p, 0, 14, 0, 39, 14, 72, "6bc3a6" if warm else "f9d6ba")
    box(p, 0, 23, -4, 35, 13, 38, "2a2647")
    box(p, 0, 31, -4, 34, 4, 29, "e4dbe4", 0.89)
    for side in [-1, 1]:
        box(p, side * 13, 17, 38, 9, 6, 4, "ffefd0", 1.3)
        box(p, side * 13, 17, -38, 10, 7, 5, "ff1739", 1.3)
        box(p, side * 17, 24, -4, 2, 9, 3, ink)
    box(p, 0, 18, -37, 12, 5, 2, "ff9151", 1.1)
    box(p, 0, 8, 0, 40, 4, 74, "744465")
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
    # Cross-dissolve the parked car into the empty groove at the first frame.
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
    tiles = [render(k / 12) for k in range(12)]
    if not cv2.imwrite(
        str(opt.output),
        np.vstack([np.hstack(tiles[j : j + 6]) for j in [0, 6]])[:, :, ::-1],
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
