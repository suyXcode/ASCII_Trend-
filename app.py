"""Play a local video as ASCII art in Windows CMD. Requires opencv-python."""
import argparse
import math
import os
import shutil
import sys
import time
from contextlib import contextmanager

import cv2
import numpy as np


@contextmanager
def screen():
    restore = None
    if os.name == "nt" and sys.stdout.isatty():
        import ctypes
        from ctypes import wintypes
        import msvcrt

        kernel = ctypes.WinDLL("kernel32")
        handle = wintypes.HANDLE(msvcrt.get_osfhandle(sys.stdout.fileno()))
        mode = wintypes.DWORD()
        if not kernel.GetConsoleMode(handle, ctypes.byref(mode)) or not kernel.SetConsoleMode(handle, mode.value | 4):
            raise SystemExit("Please run this in Windows Terminal or modern Windows CMD.")
        restore = mode.value
    try:
        sys.stdout.write("\033[?1049h\033[?25l\033[2J")
        yield
    finally:
        sys.stdout.write("\033[0m\033[?25h\033[?1049l")
        sys.stdout.flush()
        if restore is not None:
            kernel.SetConsoleMode(handle, restore)


def render(frame, palette, width, aspect, levels, fill=False, color=True):
    cols, rows = shutil.get_terminal_size()
    cols, rows = max(1, cols), max(1, rows)
    limit = min(width or cols, cols)
    h, w = frame.shape[:2]
    if fill:
        # Center crop before resizing to preserve proportions.
        ratio = limit / (rows * aspect)
        cw = min(w, max(1, round(h * ratio)))
        ch = min(h, max(1, round(w / ratio)))
        x, y = (w - cw) // 2, (h - ch) // 2
        frame = frame[y:y+ch, x:x+cw]
        size = limit, rows
    else:
        scale = min(limit / w, aspect * rows / h)
        size = max(1, round(w * scale)), max(1, round(h * scale / aspect))
    left, top = (cols - size[0]) // 2, (rows - size[1]) // 2
    small = cv2.resize(frame, size, interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    # Smooth the black and white points to avoid flickering between frames.
    low, high = np.percentile(gray, [1, 99])
    target = np.array([min(low, 65), max(high, 190)])
    if levels:
        target = 0.85 * levels[0] + 0.15 * target
    levels[:] = [target]
    low, high = target
    blur = cv2.GaussianBlur(gray, (5, 5), 1.0)
    sharp = cv2.addWeighted(gray, 1.75, blur, -0.75, 0)
    tone = np.clip((np.arange(256) - low) / (high - low), 0, 1)
    gray = np.rint(255 * tone ** 0.85).astype(np.uint8)[sharp]
    glyphs = palette[gray]
    lines = []
    if color:
        rgb = cv2.LUT(small, np.rint(255 * (np.arange(256)/255)**0.7).astype(np.uint8))
    for i, row in enumerate(glyphs):
        if color:
            line = "".join(f"\033[38;2;{r};{g};{b}m{chr(c)}" if c != 32 else " "
                           for c, (b, g, r) in zip(row.tolist(), rgb[i].tolist()))
        else:
            line = row.tobytes().decode("ascii")
        lines.append(f"\033[{top+i+1};{left+1}H" + line)
    return "".join(lines) + "\033[0m", (cols, rows, size)


def play(args):
    chars = args.chars[::-1] if args.invert else args.chars
    palette = np.frombuffer(chars.encode("ascii"), dtype=np.uint8)[
        np.linspace(0, len(chars) - 1, 256).round().astype(int)
    ]
    video = cv2.VideoCapture(args.video)
    try:
        ok, frame = video.read()
        if not ok:
            raise SystemExit("Cannot read video. Check the file path and video format.")
        fps = video.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(fps) or fps <= 0:
            fps = 30
        with screen():
            interval = 1 / (fps * args.speed)
            deadline = time.perf_counter()
            levels = []
            previous = None
            while ok:
                art, layout = render(frame, palette, args.width, args.aspect, levels, args.fill, not args.mono)
                time.sleep(max(0, deadline - time.perf_counter()))
                deadline = max(deadline + interval, time.perf_counter() + interval * 0.9)
                sys.stdout.write(("\033[2J" if previous != layout else "") + art)
                previous = layout
                sys.stdout.flush()
                ok, frame = video.read()
            time.sleep(max(0, deadline - time.perf_counter()))
    finally:
        video.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", nargs="?", help="Optional video override")
    parser.add_argument("--width", type=int, help="Maximum columns (default fits terminal)")
    parser.add_argument("--speed", type=float, default=0.5, help="Playback multiplier (default 0.5)")
    parser.add_argument("--aspect", type=float, default=2, help="Font cell height divided by width")
    parser.add_argument("--chars", default=" .:;i!+*oxOX#%MW@", help="ASCII characters from dark to bright")
    parser.add_argument("--invert", action="store_true", help="Reverse brightness for light backgrounds")
    parser.add_argument("--fill", action="store_true", help="Crop the center to fill the terminal")
    parser.add_argument("--mono", action="store_true", help="Disable RGB colors")
    args = parser.parse_args()
    if not all(math.isfinite(x) and x > 0 for x in (args.speed, args.aspect)):
        parser.error("Speed and aspect must be positive finite numbers.")
    if (args.width is not None and args.width < 1) or len(args.chars) < 2 or not args.chars.isascii() or not args.chars.isprintable():
        parser.error("Use a positive width and at least two printable ASCII characters.")
    try:
        from pathlib import Path
        local = Path(__file__).resolve().with_name("video.mp4")
        args.video = args.video or str(
            local if local.is_file() else local.with_name("video.mp4")
        )
        play(args)
    except KeyboardInterrupt:
        pass
