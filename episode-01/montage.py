#!/usr/bin/env python3
"""Montage de l'épisode 1. Usage : montage.py <dossier des sources> <sortie.mp4>"""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

src, out = sys.argv[1], sys.argv[2]
p = lambda n: os.path.join(src, n)
W, H = 1080, 1920
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
ITAL = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"

# (fichier, durée utile, fondu vers le plan suivant)
clips = [("s1.mp4", 12.2, 0.4), ("s2.mp4", 13.0, 0.5), ("s3.mp4", 12.0, 0.5),
         ("s4.mp4", 12.0, 1.0), ("s5.mp4", 15.0, 0.8), ("s6.mp4", 15.0, 0.6),
         ("s7.mp4", 8.0, 0.8), ("verset.png", 4.2, 0.6), ("question.png", 4.6, 0)]
starts, t = [], 0
for _, d, x in clips:
    starts.append(t); t += d - x
total = t

# Cartons : dernière image de la scène 7, floutée et assombrie
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "7.8", "-i", p("s7.mp4"), "-frames:v", "1", p("fond.png")], check=True)
bg = Image.open(p("fond.png")).convert("RGB")
s = max(W / bg.width, H / bg.height)
bg = bg.resize((round(bg.width * s), round(bg.height * s)))
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(38))).enhance(0.33)

def card(name, blocks):
    im = bg.copy(); d = ImageDraw.Draw(im)
    laid, h = [], 0
    for text, font, size, color, gap in blocks:
        f = ImageFont.truetype(font, size); h += gap
        for line in text.split("\n"):
            laid.append((line, f, color, h)); h += round(size * 1.32)
    for line, f, color, y in laid:
        d.text((W / 2, (H - h) / 2 + y), line, font=f, fill=color, anchor="ma")
    im.save(p(name))

NB = "\u00a0"
card("verset.png", [(f"«{NB}Une réponse douce\ncalme la fureur.{NB}»", ITAL, 100, "#FFF6E6", 0),
                    ("Proverbes 15:1", SERIF, 58, "#E9B44C", 70)])
card("question.png", [(f"Et vous,\ncomment vous parlez-vous\nlorsque l'autre se trompe{NB}?".replace("'", "’"), SERIF, 82, "#FFF6E6", 0)])

args, f = [], []
for i, (n, d, _) in enumerate(clips):
    args += (["-loop", "1", "-framerate", "24"] if n.endswith("png") else []) + ["-t", str(d), "-i", p(n)]
    f.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
             f"fps=24,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=1,trim=duration={d},setpts=PTS-STARTPTS[v{i}]")
prev = "v0"
for i in range(1, len(clips)):
    kind = "fadewhite" if i == 4 else "fade"   # « et si on recommençait ? »
    f.append(f"[{prev}][v{i}]xfade=transition={kind}:duration={clips[i-1][2]}:offset={starts[i]:.3f}[x{i}]"); prev = f"x{i}"
f.append(f"[{prev}]fade=t=in:d=0.5,fade=t=out:st={total-1.3:.3f}:d=1.3[vout]")

mix = []
def add(idx, start, chain):
    ms = round(start * 1000)
    f.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,{chain},adelay={ms}:all=1[a{idx}]"); mix.append(f"[a{idx}]")
for i, (n, d, _) in enumerate(clips[:7]):
    lvl = "loudnorm=I=-17:TP=-2:LRA=11,aresample=48000" if i in (0, 4, 5) else "alimiter=limit=0.12:level=0,volume=0.8"
    add(i, starts[i], f"{lvl},afade=t=in:d=0.2,afade=t=out:st={d-0.5}:d=0.5")
k = len(clips)
for n, scene, off in [("vo_david.mp3", 1, 1.0), ("vo_sarah.mp3", 2, 1.0), ("narr1.mp3", 3, 0.4), ("narr2.mp3", 6, 0.6)]:
    args += ["-i", p(n)]
    add(k, starts[scene] + off, "loudnorm=I=-17:TP=-2:LRA=11,aresample=48000" + (",aecho=0.8:0.5:40:0.12" if scene in (1, 2) else "")); k += 1
f.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,apad,atrim=duration={total:.3f},asplit=2[voix][cle]")
args += ["-i", p("music.mp3")]
f.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-23:TP=-3,aresample=48000,apad,atrim=duration={total:.3f},"
         f"afade=t=in:d=1.5,afade=t=out:st={total-3:.3f}:d=3[mu]")
f.append("[mu][cle]sidechaincompress=threshold=0.03:ratio=3:attack=80:release=700[mud]")
f.append("[voix][mud]amix=inputs=2:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[aout]")

subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", ";".join(f), "-map", "[vout]", "-map", "[aout]",
                "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
print("durée", round(total, 2), "débuts", [round(x, 2) for x in starts])
