"""Performance cues for the twelve lyric_film blocking studies. Units are local to the head and torso."""

from math import sin, cos, pi


def cue(i, t, u, side):
    def r(a, b):
        w = min(1, max(0, (u - a) / (b - a)))
        return w * w * (3 - 2 * w)

    def pulse(a, b, c, d):
        return r(a, b) - r(c, d)

    # eye target, brow lift, smile, open jaw, eyelid closure
    g = side > 0
    x = y = 0
    brow = 0.18
    smile = 0.4
    jaw = 0
    shut = 0
    pitch = roll = twist = 0
    if i == 0:
        x = -0.7 + 1.3 * r(0.14, 0.18) - 0.6 * r(0.62, 0.67)
        y = 0.9 - 0.95 * r(0.33, 0.41) + 0.88 * r(0.68, 0.76)
        brow = 0.85 - 0.7 * r(0.33, 0.49)
        smile = 0.16 + 0.68 * r(0.69, 0.88)
        jaw = 0.52 * pulse(0.12, 0.22, 0.33, 0.4)
        shut = pulse(0.34, 0.405, 0.68, 0.76)
        pitch = 0.11 * shut
    elif i == 1:
        shut = pulse(0.09, 0.15, 0.76, 0.88)
        pitch = 0.18 * shut
        smile = 0.3 + 0.5 * r(0.79, 0.97)
        y = -0.69 + 0.95 * r(0.75, 0.9)
    elif i == 2:
        x = -0.88 + 1.26 * r(0.27, 0.36) - 0.5 * r(0.55, 0.61)
        y = 0.92 - 0.72 * r(0.42, 0.58)
        brow = 0.98 - 0.88 * r(0.43, 0.62)
        smile = 0.12 + 0.88 * r(0.4, 0.69)
        jaw = 0.72 * pulse(0.05, 0.25, 0.47, 0.73)
        roll = 0.16 * pulse(0.09, 0.31, 0.49, 0.74)
        shut = pulse(0.39, 0.414, 0.432, 0.47)
    elif i == 3:
        x = 0.66 - 1.45 * r(0.16, 0.22)
        brow = 0.87 * pulse(0.15, 0.25, 0.48, 0.7)
        smile = 0.12 + 0.86 * r(0.34, 0.63)
        jaw = 0.48 * pulse(0.51, 0.67, 0.75, 0.94)
        twist = -0.21 * pulse(0.28, 0.51, 0.69, 0.98)
        roll = -0.12 * r(0.43, 0.73)
    elif i in (4, 5):
        shut = pulse(0.25, 0.32, 0.57, 0.64)
        x = -0.75 + 1.44 * r(0.51, 0.57)
        smile = 0.9
        jaw = 0.21 + 0.58 * pulse(0.51, 0.61, 0.74, 0.95)
        twist = 0.25 * sin(2 * pi * u)
        roll = 0.15 * sin(2 * pi * u - 0.6)
        pitch = 0.14 * cos(2 * pi * u)
    elif i == 6:
        x = -0.9 + 1.73 * r(0.17, 0.21) - 1.63 * r(0.49, 0.53) + 1.39 * r(0.78, 0.82)
        y = 0.4 - 1.3 * r(0.49, 0.56) + 1.42 * r(0.78, 0.87)
        brow = 0.71 * pulse(0.18, 0.27, 0.44, 0.56) + 0.38 * r(0.8, 0.9)
        shut = pulse(0.55, 0.61, 0.72, 0.805)
        smile = 0.19 + 0.79 * r(0.28, 0.56) - 0.3 * r(0.77, 0.92)
        jaw = 0.33 * pulse(0.19, 0.25, 0.32, 0.43)
        pitch = 0.18 * pulse(0.47, 0.63, 0.73, 0.9)
        roll = -0.21 * pulse(0.17, 0.37, 0.51, 0.71)
        twist = 0.16 * pulse(0.13, 0.34, 0.47, 0.64)
    elif i == 7:
        x = 0.7 - 1.5 * r(0.115, 0.17) + 1.64 * r(0.76, 0.81)
        y = 0.5 * r(0.76, 0.81)
        brow = 0.84 * pulse(0.12, 0.19, 0.36, 0.56) + 0.61 * r(0.79, 0.9)
        smile = 0.14 + 0.86 * r(0.25, 0.57) - 0.47 * r(0.79, 0.95)
        jaw = pulse(0.48, 0.57, 0.72, 0.84) * (0.75 + 0.24 * cos(22 * (t - 32.9)))
        shut = pulse(0.55, 0.595, 0.7, 0.765)
        pitch = -0.17 * shut + 0.1 * jaw * cos(t * 22)
        twist = -0.22 * pulse(0.19, 0.43, 0.69, 0.93)
        roll = 0.15 * pulse(0.17, 0.33, 0.48, 0.65)
    elif i == 8:
        shut = pulse(0.04, 0.19, 0.61, 0.74)
        x = -0.7 * r(0.63, 0.73)
        y = -0.65 + 0.85 * r(0.65, 0.75)
        smile = 0.05 + 0.59 * r(0.85, 0.98)
        brow = 0.48 * r(0.68, 0.81)
    elif i == 9:
        x = -side * 0.92
        y = 0.45 - 0.98 * pulse(0.26, 0.31, 0.4, 0.46)
        smile = 0.23 + 0.72 * r(0.39 + 0.075 * side, 0.75 + 0.06 * side)
        brow = 0.86 * (1 - r(0.38, 0.7))
        roll = side * 0.12 * pulse(0.16, 0.38, 0.55, 0.8)
        pitch = 0.135 * pulse(0.32, 0.39, 0.46, 0.6)
    else:
        x = -0.84 * side
        shut = r(0.26 + 0.042 * side, 0.4 + 0.042 * side) if i == 10 else 1
        smile = 0.69 + 0.22 * shut
        pitch = 0.09 * shut
    # Blink during a change of attention, never over the main reaction.
    for a in {
        0: [0.13, 0.9],
        2: [0.82],
        3: [0.13],
        5: [0.84],
        6: [0.128],
        7: [0.085, 0.905],
        9: [0.32 + 0.056 * side],
    }.get(i, []):
        shut = max(shut, pulse(a, a + 0.017, a + 0.022, a + 0.047))
    return x, y, brow, smile, jaw, shut, pitch, roll, twist


def features(box, T, R, h, i, t, u, side, hair, skin):
    girl = side > 0
    x, y, brow, smile, jaw, shut, *_ = cue(i, t, u, side)
    ink = "30152a" if girl else "29172b"
    for s in (-1, 1):
        box(h, s * 0.58, 0.085, 0, 0.12, 0.84 if girl else 0.55, 0.996, hair)
        if girl:
            ear = (
                h
                @ T(s * 0.63, -0.28, 0.46)
                @ R(0.14 * sin(7 * t) + (0.47 if i == 5 else 0.16) * sin(t * 4.2), 2)
            )
            for j, (w, c) in enumerate(
                [
                    (0.067, "ffcf2b"),
                    (0.045, "fffbdc"),
                    (0.105, "ff9f1b"),
                    (0.157, "ffcf36"),
                    (0.085, "fff4cf"),
                ]
            ):
                box(ear, 0, -0.054 * j, 0.023, w, 0.057, 0.09, c, 1)
        else:
            box(h, s * 0.59, -0.096, 0.17, 0.12, 0.23, 0.16, skin)
        # Brow peaks move independently. The upper lid covers the iris on blinks.
        b = (
            h
            @ T(s * 0.263, 0.18 + 0.075 * brow + 0.024 * s * x, 0.52)
            @ R(s * (0.13 * smile - 0.21 * brow), 2)
        )
        for j in range(-2, 3):
            box(
                b,
                s * j * 0.058,
                -0.017 * abs(j),
                0,
                0.061,
                0.061 - 0.008 * j,
                0.037,
                hair,
            )
        a = (1 - shut) * (1 - 0.2 * smile + 0.09 * brow)
        eye = h @ T(s * 0.258, -0.032, 0.505)
        if a > 0.14:
            box(eye, 0, -0.015, 0, 0.293, 0.283 * a, 0.04, "fff8ee", 1)
            iris = eye @ T(0.049 * x, (-0.015 + 0.027 * y) * a, 0.028)
            for k, (w, ht, col) in enumerate(
                [
                    (0.184, 0.263, ink),
                    (0.154, 0.231, "914525"),
                    (0.123, 0.178, "33182b"),
                ]
            ):
                box(iris, 0, k * 0.008 * a, 0.014 * k, w, ht * a, 0.022, col, 0.44)
            box(iris, 0, -0.09 * a, 0.051, 0.094, 0.034 * a, 0.013, "ef9342", 0.97)
            box(iris, -0.039, 0.049 * a, 0.068, 0.069, 0.07 * a, 0.017, "ffffff", 1.16)
            box(iris, 0.044, -0.048 * a, 0.069, 0.033, 0.033 * a, 0.014, "ffefd5", 1.1)
            box(eye, 0, -0.016 - 0.139 * a, 0.056, 0.236, 0.021, 0.03, "9b473e")
        for j in range(-2, 3):
            v = (
                0.132 * a
                - 0.018
                + 0.013 * (1 - abs(j))
                + 0.029 * shut * (1 - abs(j)) * (1 if smile > 0.52 else -1)
            )
            box(
                eye, s * j * 0.061, v, 0.091, 0.066, 0.044 if girl else 0.035, 0.03, ink
            )
        if girl:
            box(eye, 0.175 * s, 0.132 * a - 0.011, 0.088, 0.052, 0.045, 0.029, ink)
        blush = 0.045 + 0.04 * smile + (0.03 if i == 6 else 0)
        box(
            h,
            s * 0.391,
            -0.237 + 0.034 * smile,
            0.502,
            0.198,
            blush,
            0.024,
            "ff6a76" if girl else "ec7862",
            0.77,
        )
        for j in [-1, 1]:
            box(
                h,
                s * 0.391 + j * 0.048,
                -0.226 + 0.034 * smile,
                0.524,
                0.019,
                0.034,
                0.018,
                "ffc5a3",
                1,
            )
    box(h, 0, -0.19, 0.509, 0.073, 0.047, 0.046, "eb885d" if girl else "cd714c")
    # Model both corners, the jaw opening, upper teeth and lower lip separately.
    width = 0.106 + 0.244 * smile
    for j in range(-4, 5):
        f = j / 4
        top = (
            -0.324
            + 0.063 * smile * f * f
            + 0.012 * f * x
            - 0.03 * (1 - smile) * f * f
            + 0.038 * jaw
        )
        ht = 0.04 + jaw * (0.133 - 0.095 * f * f)
        box(
            h,
            f * width / 2,
            top - ht / 2,
            0.516,
            width / 8 + 0.004,
            ht,
            0.038,
            "751831",
        )
        if abs(f) < 0.83 and smile > 0.45 and jaw > 0.14:
            box(
                h,
                f * width / 2,
                top - 0.026 * jaw,
                0.542,
                width / 8 + 0.004,
                0.054 * jaw,
                0.019,
                "fff8e1",
                1.05,
            )
        if abs(f) < 0.61:
            box(
                h,
                f * width / 2,
                top - ht + 0.012 * jaw,
                0.542,
                width / 8 + 0.003,
                0.02 + 0.026 * jaw,
                0.018,
                "ef5263",
                0.75,
            )


def gesture(box, T, R, torso, i, t, u, s, coat, skin):
    """Palm-led gestures with a delayed wrist. Positive angle raises the upper arm."""
    if i not in (2, 3, 5, 6, 7):
        return False

    def ease(a, b):
        k = min(1, max(0, (u - a) / (b - a)))
        return k * k * (3 - 2 * k)

    def arc(a, b, c, d):
        return ease(a, b) - ease(c, d)

    raised = arc(0.22, 0.49, 0.69, 0.98)
    spread = 0.12
    bend = 0.22
    wave = 0
    if i == 2:
        raised = arc(0.14 + 0.064 * s, 0.51 + 0.064 * s, 0.69, 0.98)
        spread += 1.31 * raised
        bend += 0.85 * raised
    if i == 3:
        if s == 1:
            spread += 1.17 * raised
            bend += raised * (1.02 + 0.34 * sin(15 * t))
            wave = 0.32 * sin(15 * t - 0.75) * raised
        else:
            spread += 0.43 * raised
            bend += 1.67 * raised
    if i == 5:
        raised = arc(0.01, 0.25, 0.52, 0.85) if s == 1 else arc(0.24, 0.61, 0.83, 1.09)
        spread = 1.04 + 0.81 * raised + 0.22 * sin(5 * t + s)
        bend = 0.2 + 0.43 * raised
        wave = 0.39 * sin(t * 5 + s - 1)
    if i == 6:
        raised = arc(0.27, 0.54, 0.74, 0.95) if s == 1 else arc(0.04, 0.18, 0.37, 0.58)
        spread += 0.37 * raised
        bend += 1.83 * raised
    if i == 7:
        raised = arc(0.27, 0.54, 0.69, 0.91)
        if s < 0:
            spread += 0.49 * raised
            bend += 1.83 * raised
        else:
            spread += 0.97 * ease(0.57, 0.84)
            bend += 1.16 * ease(0.66, 0.96)
    shoulder = (
        torso
        @ T(0.465 * s, 0.668 + 0.09 * raised, 0)
        @ R(-(0.17 if i == 5 else 0.61) * raised, 0)
        @ R(s * spread, 2)
    )
    box(shoulder, 0, -0.19, 0, 0.226, 0.416, 0.246, coat)
    elbow = (
        shoulder
        @ T(0, -0.37, 0)
        @ R(-0.23 if i == 5 else -0.48 - 0.27 * raised, 0)
        @ R(s * bend, 2)
    )
    box(elbow, 0, -0.146, 0, 0.199, 0.336, 0.208, coat)
    box(elbow, 0, -0.285, 0, 0.223, 0.067, 0.228, "ffbf37", 1)
    palm = elbow @ T(0, -0.323, 0) @ R(s * wave, 2) @ R(-0.19, 0)
    box(palm, 0, -0.088, 0, 0.172, 0.179, 0.14, skin)
    box(palm, -s * 0.091, -0.071, 0.047, 0.073, 0.10, 0.079, skin)
    for n in (-1, 0, 1):
        box(palm, 0.055 * n, -0.18 + 0.017 * abs(n), 0.016, 0.049, 0.099, 0.101, skin)
    return True


def keys(u, *pairs):
    """Seekable normalized shot-time keys. Use actual word accents when retiming a shot."""
    for (a, x), (b, y) in zip(pairs, pairs[1:]):
        if u <= b:
            k = min(1, max(0, (u - a) / (b - a)))
            return x + (y - x) * k * k * (3 - 2 * k)
    return pairs[-1][1]
