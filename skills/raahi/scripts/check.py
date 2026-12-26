"""Decode the full edit, check framing proxies, write a contact sheet."""

import sys, json, subprocess
from pathlib import Path
import cv2, numpy as np

needle = sys.argv[3:] == ["--needle"]
src, out = map(Path, sys.argv[1:3])
if out.exists():
    raise FileExistsError(out)
streams = json.loads(
    subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(src)]
    )
)["streams"]
if [st["codec_name"] for st in streams] != (["h264", "aac"] if needle else ["h264"]):
    raise ValueError("Expected H.264 with AAC only for --needle")
if needle:
    pcm = np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(src),
                "-ac",
                "1",
                "-ar",
                "48000",
                "-f",
                "f32le",
                "-",
            ]
        ),
        "<f4",
    )
    onset = np.flatnonzero(abs(pcm) > 0.03)
    if (
        not onset.size
        or abs(onset[0] / 48000 - 3) > 0.002
        or abs(pcm[240000:]).max() > 0.002
    ):
        raise ValueError("Check stylus timing and silence after the effect")
    print(
        "Contact seconds", onset[0] / 48000, "Peak dBFS", 20 * np.log10(abs(pcm).max())
    )
v = streams[0]
if v["width"] * 16 != v["height"] * 9 or v["pix_fmt"] != "yuv420p":
    raise ValueError("Check dimensions or pixel format")
cap = cv2.VideoCapture(str(src))
frames = []
flat = []
cut = []
stuck = []
run = 0
while True:
    ok, x = cap.read()
    if not ok:
        break
    y = cv2.resize(x, (162, 288), interpolation=cv2.INTER_AREA)
    if y.std(axis=(0, 1)).mean() < 8:
        flat.append(len(frames))
    if frames:
        diff = cv2.absdiff(y, frames[-1]).mean()
        if diff > 48:
            cut.append(len(frames))
        run = run + 1 if diff < 0.25 else 0
        if run == 12:
            stuck.append(len(frames))
    frames.append(y)
cap.release()
if not frames or len(frames) != int(v["nb_frames"]):
    raise ValueError("Incomplete decode")
tiles = [frames[int(k)] for k in np.linspace(0, len(frames) - 1, 20)]
if not cv2.imwrite(
    str(out), np.vstack([np.hstack(tiles[i : i + 5]) for i in range(0, 20, 5)])
):
    raise IOError(out)
print(
    "Dimensions",
    v["width"],
    v["height"],
    "seconds",
    v["duration"],
    "frames",
    len(frames),
)
print(
    "Inspect possible occlusions",
    flat[:16],
    "cuts",
    cut[:16],
    "holds",
    stuck[:16],
    "loop mean absolute pixel change",
    round(cv2.absdiff(frames[0], frames[-1]).mean(), 2),
)
