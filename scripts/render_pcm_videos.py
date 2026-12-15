"""Render matched Ra=10^6 PCM clips from the paper's exported OpenFOAM fields.

Run with the Python environment used for the paper's analysis, plus imageio-ffmpeg:
    python scripts/render_pcm_videos.py

The four clips share a dimensionless clock and temperature scale. Velocity is
scaled per frame, as in the original animation, to reveal the flow structure.
A case holds its fully melted field after its melting time.
"""

from pathlib import Path
from functools import lru_cache
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "mathtext.fontset": "cm",
})

ANALYSIS = Path("/Users/mohammadreza/Desktop/GitHub/20261119PCM/analysis")
sys.path.insert(0, str(ANALYSIS))
import pipeline as P  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "images/pcm/videos"
FRAMES = Path("/tmp/pcm-video-frames")
CASES = ("N", "L", "TL", "TLB")
MELT_TIME = {"N": 6.17, "L": 2.45, "TL": 1.44, "TLB": 1.12}
DT = {"N": 0.02, "L": 0.01, "TL": 0.01, "TLB": 0.01}
TIMES = np.round(np.arange(0.1, 6.201, 0.05), 2)
FRAME_SIZE = 400
HEADER_SIZE = 32
COLORBAR_SIZE = 48
PANEL_GAP = 32
FRAME_RATE = 16


def load_case(case, t):
    frame_t = round(min(t, MELT_TIME[case]) / DT[case]) * DT[case]
    q = round(frame_t / DT[case]) - 1
    return read_case(case, q, frame_t)


@lru_cache(maxsize=16)
def read_case(case, q, frame_t):
    case_dir, data_dir = P.runs()[(case, 6)]
    grid = P.load_grid(str(Path(data_dir) / f"data_{q}.csv"))
    if grid is None:
        raise ValueError(f"Incomplete grid: {case}, data_{q}.csv")
    params = P.read_parameters(case_dir)
    observed_t = grid["time"] * params["kappa_pcm"] / P.H**2
    if abs(observed_t - frame_t) > 0.002:
        raise ValueError(f"Unexpected time for {case}: {observed_t} instead of {frame_t}")
    return grid, params


def render(case, t, target):
    grid, params = load_case(case, t)
    x, y = grid["x"] / P.H, grid["y"] / P.H
    theta = np.clip((grid["T"] - params["Tref"]) / params["dT"], 0, 1)
    speed = np.hypot(grid["u"], grid["v"]) * P.H / params["kappa_pcm"]

    scale = float(speed.max()) if case != "N" and speed.max() >= 0.01 else 1.0
    if case == "N":
        speed = np.zeros_like(speed)

    fig = plt.figure(figsize=(4, (FRAME_SIZE + HEADER_SIZE) / 100), dpi=100, facecolor="white")
    ax = fig.add_axes([0, 0, 1, FRAME_SIZE / (FRAME_SIZE + HEADER_SIZE)])
    ax.imshow(speed, extent=[x.min(), x.max(), y.min(), y.max()], origin="lower",
              cmap="jet", vmin=0, vmax=scale, interpolation="bilinear", aspect="auto")
    ax.imshow(theta[:, ::-1], extent=[1-x.max(), 1-x.min(), y.min(), y.max()], origin="lower",
              cmap="jet", vmin=0, vmax=1, interpolation="bilinear", aspect="auto")

    # White streamlines reveal the moving cells in the velocity half.
    if case != "N" and speed.max() >= 0.01:
        u = grid["u"] * P.H / params["kappa_pcm"]
        psi = np.zeros_like(u)
        psi[1:, :] = -np.cumsum(0.5 * (u[1:, :] + u[:-1, :]) * np.diff(y)[:, None], axis=0)
        amp = float(np.abs(psi).max())
        if amp > 0:
            levels = amp * np.array([-0.8, -0.5, -0.2, -0.05, 0.05, 0.2, 0.5, 0.8])
            ax.contour(x, y, psi, levels=levels, colors="white", linewidths=0.45, alpha=0.85)

    # The same f=0.5 front is drawn on each half, as in the existing animation.
    ix = np.where((x > 1e-9) & (x < 0.5 - 1e-9))[0]
    iy = np.where((y > 1e-9) & (y < 1 - 1e-9))[0]
    melt = grid["gl"][np.ix_(iy, ix)]
    if melt.min() < 0.5 < melt.max():
        ax.contour(x[ix], y[iy], melt, levels=[0.5], colors="white", linewidths=1.3)
        ax.contour(1-x[ix][::-1], y[iy], melt[:, ::-1], levels=[0.5], colors="white", linewidths=1.3)

    edge = dict(color="0.8", lw=0.9)
    ax.plot([x.min(), 1-x.min()], [1, 1], **edge)
    if case != "N":
        ax.plot([0, 0], [0, 1], **edge)
        ax.plot([1, 1], [0, 1], **edge)
    if case in ("TL", "TLB"):
        ax.plot([x.min(), 1-x.min()], [1.05, 1.05], **edge)
    if case == "TLB":
        ax.plot([x.min(), 1-x.min()], [0, 0], **edge)
    ax.plot([0.5, 0.5], [y.min(), y.max()], color="black", lw=2.2)
    ax.set(xlim=(x.min(), 1-x.min()), ylim=(y.min(), y.max()))
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_linewidth(3.5)

    fig.text(0.25, 1 - HEADER_SIZE / (2 * (FRAME_SIZE + HEADER_SIZE)),
             "Velocity", ha="center", va="center", fontsize=13)
    fig.text(0.75, 1 - HEADER_SIZE / (2 * (FRAME_SIZE + HEADER_SIZE)),
             r"$\theta$", ha="center", va="center", fontsize=16)

    fig.savefig(target, dpi=100, pad_inches=0)
    plt.close(fig)


def encode_gif(frame_dir, output):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    palette = frame_dir / "palette.png"
    source = str(frame_dir / "%03d.png")
    subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                    "-framerate", str(FRAME_RATE), "-i", source,
                    "-vf", "palettegen=stats_mode=diff", str(palette)], check=True)
    subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                    "-framerate", str(FRAME_RATE), "-i", source, "-i", str(palette),
                    "-lavfi", "paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                    "-loop", "0", str(output)], check=True)


def add_colorbars():
    """Place the paper-style field scales between each heading and its plot."""
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Times New Roman.ttf", 13)
    cmap = plt.get_cmap("jet")
    gradient = [tuple(int(255 * channel) for channel in cmap(i / 127)[:3])
                for i in range(128)]
    for i, t in enumerate(TIMES):
        for case in CASES:
            path = FRAMES / case / f"{i:03d}.png"
            with Image.open(path) as source:
                source = source.convert("RGB")
                frame = Image.new("RGB", (FRAME_SIZE, FRAME_SIZE + HEADER_SIZE + COLORBAR_SIZE), "white")
                frame.paste(source.crop((0, 0, FRAME_SIZE, HEADER_SIZE)), (0, 0))
                frame.paste(source.crop((0, HEADER_SIZE, FRAME_SIZE, FRAME_SIZE + HEADER_SIZE)),
                            (0, HEADER_SIZE + COLORBAR_SIZE))

            if case == "N":
                maximum = 1.0
            else:
                grid, params = load_case(case, float(t))
                maximum = float(np.hypot(grid["u"], grid["v"]).max()
                                * P.H / params["kappa_pcm"])
                maximum = max(maximum, 1.0)

            draw = ImageDraw.Draw(frame)
            for x0, high in ((36, maximum), (236, 1.0)):
                labels = ("0", f"{high / 2:.1f}", f"{high:.1f}") if x0 == 36 else ("0", "0.5", "1")
                for x, label in zip((x0, x0 + 64, x0 + 128), labels):
                    draw.text((x, HEADER_SIZE + 4), label, fill="black", font=font, anchor="mt")
                for j, color in enumerate(gradient):
                    draw.line((x0 + j, HEADER_SIZE + 25, x0 + j, HEADER_SIZE + 39), fill=color)
                draw.rectangle((x0, HEADER_SIZE + 25, x0 + 127, HEADER_SIZE + 39),
                               outline="black", width=1)
            frame.save(path)

        if i % 10 == 0:
            print(f"Added field scales ({i+1}/{len(TIMES)})", flush=True)


def compose_strip():
    width = 4 * FRAME_SIZE + 3 * PANEL_GAP
    height = FRAME_SIZE + HEADER_SIZE + COLORBAR_SIZE
    for i in range(len(TIMES)):
        strip = Image.new("RGB", (width, height), "white")
        for j, case in enumerate(CASES):
            with Image.open(FRAMES / case / f"{i:03d}.png") as frame:
                strip.paste(frame.convert("RGB"), (j * (FRAME_SIZE + PANEL_GAP), 0))
        strip.save(FRAMES / "all" / f"{i:03d}.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    FRAMES.mkdir(parents=True, exist_ok=True)
    for case in CASES:
        (FRAMES / case).mkdir(exist_ok=True)
    (FRAMES / "all").mkdir(exist_ok=True)

    if "--strip-only" in sys.argv:
        compose_strip()
        encode_gif(FRAMES / "all", OUT / "pcm-all-ra1e6.gif")
        return

    for i, t in enumerate(TIMES):
        for case in CASES:
            target = FRAMES / case / f"{i:03d}.png"
            render(case, float(t), target)
        if i % 5 == 0:
            print(f"Rendered t* = {t:.2f} ({i+1}/{len(TIMES)})", flush=True)

    add_colorbars()
    compose_strip()

    for case in CASES:
        encode_gif(FRAMES / case, OUT / f"pcm-{case.lower()}-ra1e6.gif")
        print(f"Encoded {case}", flush=True)

    encode_gif(FRAMES / "all", OUT / "pcm-all-ra1e6.gif")
    print("Encoded synchronized four-case comparison", flush=True)


if __name__ == "__main__":
    main()
