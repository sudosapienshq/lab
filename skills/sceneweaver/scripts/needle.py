"""Original nonmusical stylus and short run-in surface noise."""

import wave
import numpy as np


def contact(path, frames):
    rate = 48000
    rng = np.random.default_rng(1227)
    x = np.zeros(frames * 2000)
    t = np.arange(rate * 2) / rate

    def noise(n):
        return np.convolve(rng.normal(size=len(t)), np.ones(n) / np.sqrt(n), "same")

    def impact(d):
        z = np.maximum(0, t - d)
        return (t >= d) * (
            0.59
            * np.exp(-z * 33)
            * np.sin(2 * np.pi * (82 * z + 1.25 * (1 - np.exp(-60 * z))))
            + 0.32 * np.exp(-z * 64) * np.sin(2 * np.pi * 246 * z)
            + 0.17 * np.exp(-z * 173) * np.sin(2 * np.pi * 914 * z)
            + 0.24 * noise(5) * np.exp(-z * 430)
        )

    signal = impact(0) + 0.27 * impact(0.034) + 0.085 * impact(0.061)
    hiss = 0.014 * (noise(10) - noise(90) * 0.34) + 0.005 * noise(2)
    for j in range(64):
        z = t - rng.uniform(0.02, 1.38)
        f = rng.uniform(590, 3700)
        hiss += (
            (z >= 0)
            * rng.uniform(0.018, 0.126)
            * np.exp(-np.maximum(z, 0) * rng.uniform(510, 2200))
            * np.cos(6.283 * f * z)
        )
    signal += hiss * np.exp(-1.85 * t) * np.clip(3 - 2 * t, 0, 1)
    x[3 * rate : 5 * rate] = signal * (0.62 / np.max(abs(signal)))
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        w.writeframes((32767 * x).astype("<i2").tobytes())
