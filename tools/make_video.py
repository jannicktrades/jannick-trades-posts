#!/usr/bin/env python3
"""Macht aus einem 1080x1350-Post (JPEG) ein Hochformat-Video 1080x1920 fuer Reels, TikTok und Shorts.

Ablauf im Video: Headline steht sofort, dann laeuft der Inhalt von oben nach unten auf,
danach bleibt das komplette Bild stehen. Oben und unten wird mit der Hintergrundfarbe
des Posts aufgefuellt. Stille Tonspur, damit alle Plattformen das Video annehmen.

Aufruf: python3 make_video.py <eingabe.jpg> <ausgabe.mp4> [dauer_sek=11]
"""
import subprocess, sys
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
dur = float(sys.argv[3]) if len(sys.argv) > 3 else 11.0

im = Image.open(src).convert("RGB")
if im.size != (1080, 1350):
    im = im.resize((1080, 1350))
    im.save(src + ".tmp.jpg", quality=95)
    src = src + ".tmp.jpg"
r, g, b = im.getpixel((12, 12))
bg = f"0x{r:02X}{g:02X}{b:02X}"

TOP = 285            # Bild sitzt mittig: (1920-1350)/2
HEAD = 340           # so viel vom Post (Headline) ist ab Sekunde 0 sichtbar
REVEAL_START, REVEAL_LEN = 0.8, 4.0
y_expr = f"{TOP + HEAD}+{1350 - HEAD}*min(max((t-{REVEAL_START})/{REVEAL_LEN},0),1)"

vf = (
    f"[1:v]scale=1080:1350[p];[0:v][p]overlay=0:{TOP}[v0];"
    f"color=c={bg}:s=1080x1350:r=30:d={dur}[m];"
    f"[v0][m]overlay=x=0:y='{y_expr}':eval=frame[v]"
)
cmd = [
    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
    "-f", "lavfi", "-i", f"color=c={bg}:s=1080x1920:r=30:d={dur}",
    "-loop", "1", "-t", str(dur), "-i", src,
    "-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=44100:cl=stereo",
    "-filter_complex", vf, "-map", "[v]", "-map", "2:a",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", "-t", str(dur), out,
]
subprocess.run(cmd, check=True)
print(out)
