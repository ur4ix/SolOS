"""Generates assets/shield-demo.gif (terminal demo of solos-shield check).
The README banner is rendered from tools/readme-banner.html."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..", "assets")
os.makedirs(ROOT, exist_ok=True)
F = "/usr/share/fonts/truetype/dejavu/"
mono = lambda s: ImageFont.truetype(F + "DejaVuSansMono.ttf", s)
monob = lambda s: ImageFont.truetype(F + "DejaVuSansMono-Bold.ttf", s)
PURPLE, GREEN, BG = (183, 164, 255), (99, 245, 200), (13, 10, 28)

# ---------------- terminal demo gif ----------------
W, H = 960, 420
RED, YEL, FG, DIM = (255, 122, 138), (255, 210, 120), (238, 234, 254), (164, 156, 200)
script = [
    ("solos-shield check https://pump-solana.fun/claim",
     [("BLOCKED", RED, True), ("  pump-solana.fun is a known scam / phishing domain.", FG, False)]),
    ("solos-shield check live-pumpfun.co",
     [("BLOCKED", RED, True), ("  live-pumpfun.co is a known scam / phishing domain.", FG, False)]),
    ("solos-shield check pump.fun",
     [("not listed", YEL, False), ("  pump.fun is not on the blocklist.", FG, False)]),
]
fm, fmb = mono(19), monob(19)
LH = 30

def frame(lines, cursor=True):
    im = Image.new("RGB", (W, H), (20, 15, 36))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, W, 38), fill=(36, 27, 61))
    for i, c in enumerate([(255, 95, 87), (255, 189, 46), (39, 201, 63)]):
        dr.ellipse((16 + i * 24, 12, 30 + i * 24, 26), fill=c)
    dr.text((W // 2 - 110, 10), "trencher@solos: ~", font=mono(16), fill=DIM)
    y = 58
    for parts in lines:
        x = 22
        for text, col, b in parts:
            dr.text((x, y), text, font=fmb if b else fm, fill=col)
            x += dr.textlength(text, font=fmb if b else fm)
        y += LH
    if cursor:
        dr.rectangle((x + 2, y - LH + 4, x + 12, y - LH + 24), fill=GREEN)
    return im

frames, durs, hist = [], [], []
prompt = [("trencher@solos", GREEN, True), (":~$ ", PURPLE, False)]
for cmd, out in script:
    for i in range(0, len(cmd) + 1, 2):
        frames.append(frame(hist + [prompt + [(cmd[:i], FG, False)]])); durs.append(45)
    hist = hist + [prompt + [(cmd, FG, False)], out, [("", FG, False)]]
    frames.append(frame(hist + [prompt])); durs.append(1300)
frames[-1:] = [frame(hist + [prompt])]; durs[-1] = 3000
pal = [f.convert("P", palette=Image.ADAPTIVE, colors=64) for f in frames]
pal[0].save(os.path.join(ROOT, "shield-demo.gif"), save_all=True, append_images=pal[1:], duration=durs, loop=0)
print("assets ok", len(frames), "frames")
