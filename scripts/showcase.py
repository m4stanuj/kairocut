"""Render the original KairoCut motion gallery with Pillow and FFmpeg."""

from __future__ import annotations

import argparse
import math
import random
import subprocess
import sys
import tempfile
import wave
from array import array
from collections.abc import Callable
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mcp"))

import video_director_server as director

FPS = 24
DURATION = 6
PORTRAIT = (540, 960)
LANDSCAPE = (960, 540)
Canvas = Callable[[ImageDraw.ImageDraw, float], None]


def label(draw, point, text, size, color, *, bold=False, anchor="la"):
    font = ImageFont.load_default(size=size)
    draw.text(
        point,
        text,
        font=font,
        fill=color,
        anchor=anchor,
        stroke_width=int(bold),
        stroke_fill=color,
    )


def easing(progress):
    return 1 - (1 - max(0, min(progress, 1))) ** 3


def lyric(draw, t):
    """An original lyric line, on a moving record-sleeve composition."""
    cream, ink, red = "#f2d9ad", "#21221c", "#a13426"
    draw.rectangle((0, 0, 960, 540), fill=cream)
    cx, cy = 250, 270
    for radius in range(192, 58, -9):
        draw.ellipse(
            (cx - radius, cy - radius, cx + radius, cy + radius),
            fill=ink if radius == 192 else None,
            outline="#4b4a3e",
            width=2,
        )
    draw.ellipse((193, 213, 307, 327), fill=red)
    draw.ellipse((245, 265, 255, 275), fill=cream)
    for n in range(12):
        angle = n * math.tau / 12 + t * 1.6
        x, y = cx + 131 * math.cos(angle), cy + 131 * math.sin(angle)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=cream)
    line = ("We keep", "the morning", "in our pockets")
    start = (0.5, 1.5, 3)
    label(draw, (495, 111), "KAIROCUT  /  LYRIC STUDY", 20, red, bold=True)
    for i, words in enumerate(line):
        k = easing((t - start[i]) * 3)
        if k:
            label(
                draw,
                (495, 171 + i * 59 + (1 - k) * 24),
                words,
                55,
                red if i == 2 else ink,
                bold=True,
            )
    draw.line((495, 395, 874, 395), fill=ink, width=2)
    draw.line((495, 395, 495 + 379 * t / DURATION, 395), fill=red, width=6)
    label(draw, (495, 417), "ORIGINAL LINES  /  CUE-TIMED TYPE", 18, ink)


def beat(draw, t):
    """Hard cuts land on the half-second hits in the original score."""
    palettes = (
        ("#dd412c", "#f6dfac"),
        ("#f6dfac", "#243c34"),
        ("#243c34", "#f6dfac"),
        ("#232321", "#ed7148"),
    )
    hit = int(t * 2)
    bg, fg = palettes[hit % len(palettes)]
    draw.rectangle((0, 0, 540, 960), fill=bg)
    phase = (t * 2) % 1
    radius = 132 + 45 * (1 - easing(phase))
    draw.ellipse(
        (270 - radius, 432 - radius, 270 + radius, 432 + radius), outline=fg, width=12
    )
    for j in range(12):
        a = j * math.tau / 12 + hit * 0.13
        draw.line(
            (
                270 + radius * math.cos(a),
                432 + radius * math.sin(a),
                270 + 203 * math.cos(a),
                432 + 203 * math.sin(a),
            ),
            fill=fg,
            width=4,
        )
    label(
        draw,
        (270, 431),
        ("CUT", "ON", "THE", "HIT")[hit % 4],
        80,
        fg,
        bold=True,
        anchor="mm",
    )
    for j in range(12):
        x = 102 + 28 * j
        draw.rectangle((x, 670, x + 15, 677), fill=fg if j <= hit else None, outline=fg)
    label(draw, (270, 175), "KAIROCUT  /  BEAT EDIT", 21, fg, anchor="mm")


def portrait(draw, t):
    """Synthetic subject for the clipping and caption placement proof."""
    ink, paper, red = "#282d25", "#ecddba", "#b33f2a"
    draw.rectangle((0, 0, 540, 960), fill=paper)
    draw.rectangle((34, 140, 506, 746), fill="#d4bc90", outline=ink, width=2)
    offset = 12 * math.sin(t * 2)
    draw.ellipse((121 + offset, 470, 419 + offset, 731), fill="#3b5244")
    draw.ellipse((183 + offset, 301, 357 + offset, 525), fill="#9e634b")
    draw.pieslice((175 + offset, 268, 365 + offset, 448), 180, 360, fill=ink)
    for eye in (232, 305):
        draw.ellipse((eye + offset - 5, 404, eye + offset + 5, 414), fill=ink)
    draw.arc((246 + offset, 436, 295 + offset, 467), 0, 180, fill=ink, width=4)
    label(
        draw, (270, 188), "KAIROCUT  /  PORTRAIT CLIP", 21, ink, anchor="mm", bold=True
    )
    draw.line((68, 705, 472, 705), fill=paper, width=2)
    draw.line((68, 705, 68 + 404 * t / DURATION, 705), fill=red, width=6)


def effects(draw, t):
    """One effect at a time: word punch, marker, then count-up."""
    ink, paper, orange = "#252824", "#e8e1c7", "#b8432c"
    draw.rectangle((0, 0, 540, 960), fill=paper)
    for x in range(28, 540, 28):
        for y in range(28, 960, 28):
            draw.point((x, y), fill="#9a9077")
    label(draw, (270, 170), "KAIROCUT  /  MOTION EFFECTS", 22, ink, anchor="mm")
    section = int(t / 2)
    k = easing((t % 2) * 2)
    if section == 0:
        label(
            draw, (270, 448), "PUNCH", int(50 + 57 * k), orange, bold=True, anchor="mm"
        )
        draw.arc((78, 326, 462, 570), 165, 355, fill=ink, width=4)
    elif section == 1:
        draw.rectangle((73, 450, 73 + 394 * k, 498), fill="#dbab39")
        label(draw, (270, 444), "MARK IT", 78, ink, bold=True, anchor="mm")
    else:
        label(
            draw,
            (270, 439),
            f"{round(100 * k):02}%",
            125,
            orange,
            bold=True,
            anchor="mm",
        )
        draw.line((98, 527, 442, 527), fill=ink, width=4)
        draw.line((98, 527, 98 + 344 * k, 527), fill=orange, width=12)
    label(
        draw,
        (270, 650),
        ("WORD SCALE", "MARKER WIPE", "COUNT-UP")[section],
        21,
        ink,
        bold=True,
        anchor="mm",
    )


def paper(draw, t):
    """Cut-paper monsoon scene with independent foreground/background motion."""
    bg, ink = "#e5c690", "#263c32"
    draw.rectangle((0, 0, 540, 960), fill=bg)
    rng = random.Random(42)
    for _ in range(2500):
        draw.point((rng.randrange(540), rng.randrange(960)), fill="#d4b381")
    draw.ellipse((313, 234 - t * 5, 445, 366 - t * 5), fill="#a94a32")
    for i, color in enumerate(("#8b9a76", "#596f5a", ink)):
        base = 486 + i * 100
        points = [
            (x, base + 63 * math.sin(x / 103 + i + t * (0.12 + i * 0.09)))
            for x in range(0, 561, 10)
        ]
        draw.polygon([*points, (560, 960), (0, 960)], fill=color)
    for i in range(37):
        x = (i * 83 - t * 61) % 560
        y = 345 + (i * 39 + t * 170) % 470
        draw.line((x, y, x - 9, y + 17), fill="#ded0a6", width=2)
    label(draw, (37, 159), "KAIROCUT  /  ILLUSTRATED STORY", 20, ink)
    label(draw, (35, 242), "The rain", 67, ink, bold=True)
    label(draw, (35, 318), "returns.", 67, ink, bold=True)


def orbit(draw, t):
    """Rotate and perspective-project a cuboid using an original mesh."""
    paper_color, ink = "#e0dec7", "#222e29"
    draw.rectangle((0, 0, 960, 540), fill=paper_color)
    draw.ellipse((484, 426, 874, 467), fill="#bcbda3")
    a, b = t * math.tau / DURATION, 0.36
    vertices = (
        (-1, -1, -1),
        (1, -1, -1),
        (1, 1, -1),
        (-1, 1, -1),
        (-1, -1, 1),
        (1, -1, 1),
        (1, 1, 1),
        (-1, 1, 1),
    )
    rotated = []
    for x, y, z in vertices:
        x, z = x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)
        y, z = y * math.cos(b) - z * math.sin(b), y * math.sin(b) + z * math.cos(b)
        rotated.append((x, y, z))
    faces = (
        (0, 1, 2, 3),
        (4, 5, 6, 7),
        (0, 4, 7, 3),
        (1, 5, 6, 2),
        (0, 1, 5, 4),
        (3, 2, 6, 7),
    )
    colors = ("#c15133", "#e7ad58", "#626f50", "#a83d2b", "#344d42", "#efd59a")
    ordered = sorted(
        zip(faces, colors), key=lambda face: -sum(rotated[i][2] for i in face[0])
    )
    for face, color in ordered:
        screen = [
            (680 + x * 590 / (z + 5.1), 278 - y * 590 / (z + 5.1))
            for x, y, z in (rotated[i] for i in face)
        ]
        draw.polygon(screen, fill=color, outline=ink, width=3)
    label(draw, (55, 131), "KAIROCUT  /  3D STUDY", 20, ink)
    label(draw, (52, 210), "Turntable", 68, ink, bold=True)
    label(draw, (55, 321), "Rotation  /  perspective  /  depth", 21, ink)
    draw.line((55, 372, 386, 372), fill=ink, width=2)


SCENES = {
    "lyric": (LANDSCAPE, lyric),
    "beat": (PORTRAIT, beat),
    "portrait": (PORTRAIT, portrait),
    "effects": (PORTRAIT, effects),
    "paper": (PORTRAIT, paper),
    "orbit": (LANDSCAPE, orbit),
}


def write_score(path, scene):
    sample_rate = 22050
    samples = array("h")
    for n in range(sample_rate * DURATION):
        t = n / sample_rate
        if scene == "portrait" and 2 <= t < 3:
            samples.append(0)
            continue
        phase = t % 0.5
        note = (196, 247, 294, 330)[int(t * 2) % 4]
        pluck = math.sin(math.tau * note * t) * math.exp(-8 * phase)
        kick = math.sin(math.tau * 72 * t) * math.exp(-37 * phase)
        bed = 0 if scene == "beat" else 0.09 * math.sin(math.tau * 98 * t)
        fade = min(1, phase * 350, (DURATION - t) * 150)
        samples.append(int((0.26 * pluck + 0.32 * kick + bed) * fade * 26000))
    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(str(path), "wb") as audio:
        audio.setparams((1, 2, sample_rate, 0, "NONE", "not compressed"))
        audio.writeframes(samples.tobytes())


def render_scene(scene, output, scratch):
    size, paint = SCENES[scene]
    ffmpeg = director._find_bin("ffmpeg")
    score = scratch / "score.wav"
    write_score(score, scene)
    raw = scratch / "raw.mp4" if scene == "portrait" else output / f"{scene}.mp4"
    with (
        tempfile.TemporaryFile() as log,
        subprocess.Popen(
            [
                ffmpeg,
                "-y",
                "-v",
                "error",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                f"{size[0]}x{size[1]}",
                "-r",
                str(FPS),
                "-i",
                "pipe:0",
                "-i",
                str(score),
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-movflags",
                "+faststart",
                "-shortest",
                str(raw),
            ],
            stdin=subprocess.PIPE,
            stderr=log,
        ) as proc,
    ):
        assert proc.stdin is not None
        try:
            for i in range(FPS * DURATION):
                frame = Image.new("RGB", size)
                paint(ImageDraw.Draw(frame), i / FPS)
                proc.stdin.write(frame.tobytes())
        except BrokenPipeError:
            pass
        finally:
            proc.stdin.close()
        if proc.wait() != 0:
            log.seek(0)
            raise RuntimeError(log.read().decode(errors="replace"))

    final = output / f"{scene}.mp4"
    if scene == "portrait":
        cut = scratch / "cut.mp4"
        result = director.remove_silence(str(raw), str(cut))
        if result["silences_removed"] != 1:
            raise RuntimeError(
                f"Expected one removed pause, got {result['silences_removed']}"
            )
        srt = scratch / "portrait.srt"
        srt.write_text(
            "1\n00:00:00,400 --> 00:00:01,900\nKeep the subject in frame.\n\n"
            "2\n00:00:02,300 --> 00:00:04,700\nLeave room for captions.\n",
            encoding="utf-8",
        )
        director.build_contact_sheet(
            str(cut), str(output / "portrait-before-captions.png")
        )
        director.burn_subtitles(str(cut), str(srt), str(final), safe_zone_9x16=True)

    director.extract_frame(
        str(final), 3.6 if scene == "lyric" else 1.1, str(output / f"{scene}.png")
    )
    meta = director.probe_media(str(final))
    print(
        f"{scene:8} {meta['video']['width']}x{meta['video']['height']} "
        f"{meta['duration_sec']:.2f}s  {meta['audio']['codec']}"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output" / "showcase")
    parser.add_argument("--scene", choices=tuple(SCENES), action="append")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    for scene in args.scene or SCENES:
        with tempfile.TemporaryDirectory(prefix="kairocut-") as folder:
            render_scene(scene, output, Path(folder))


if __name__ == "__main__":
    main()
