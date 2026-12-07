#!/usr/bin/env python3
"""Render one vertical "mind-blowing fact" reel (1080x1920, ~12-25 s).

Usage:  python3 tools/make_reel.py scripts/022-example.json videos/022-example.mp4

Script JSON:
{
  "id": "022-example",
  "theme": "red" | "blue" | "purple" | "green" | "orange" | "teal",
  "lines": [                       # one line = one sentence of narration
    {"text": "Octopuses have THREE hearts.", "emoji": "🐙", "hl": ["THREE"]},
    ...
  ]
}
Voice: Kokoro (offline). Model files are downloaded to ~/.cache/kokoro on first run.
"""
import json, math, os, random, subprocess, sys, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
HANDLE = "@gafnerjonathan55"
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
CACHE = os.path.expanduser("~/.cache/kokoro")
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
THEMES = {
    "red": ((120, 18, 30), (25, 4, 8)), "blue": ((20, 50, 140), (4, 8, 30)),
    "purple": ((90, 30, 140), (15, 5, 30)), "green": ((15, 110, 70), (3, 22, 14)),
    "orange": ((170, 70, 10), (30, 10, 2)), "teal": ((10, 110, 120), (2, 22, 26)),
}
YELLOW = (255, 214, 0)


def ensure_model():
    os.makedirs(CACHE, exist_ok=True)
    for f in ("kokoro-v1.0.int8.onnx", "voices-v1.0.bin"):
        p = os.path.join(CACHE, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            subprocess.run(["curl", "-sSL", "-o", p, MODEL_URL + f], check=True)
    return os.path.join(CACHE, "kokoro-v1.0.int8.onnx"), os.path.join(CACHE, "voices-v1.0.bin")


def tts(lines, wav_path, voice="am_michael", speed=1.12):
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro(*ensure_model())
    sr, chunks, words, t = 24000, [], [], 0.25
    chunks.append(np.zeros(int(sr * 0.25), dtype=np.float32))
    for li, line in enumerate(lines):
        s, sr = k.create(line["text"], voice=voice, speed=speed, lang="en-us")
        s = np.asarray(s, dtype=np.float32)
        nz = np.where(np.abs(s) > 0.01)[0]  # trim silence
        if len(nz):
            s = s[max(0, nz[0] - 600): nz[-1] + 1200]
        dur = len(s) / sr
        ws = line["text"].split()
        weights = [len(w) + 2 for w in ws]
        tot, acc = sum(weights), 0
        for w, wt in zip(ws, weights):
            words.append({"w": w, "s": t + dur * acc / tot, "line": li})
            acc += wt
        chunks.append(s)
        gap = 0.18
        chunks.append(np.zeros(int(sr * gap), dtype=np.float32))
        t += dur + gap
    audio = np.concatenate(chunks)
    sf.write(wav_path, audio, sr)
    for i, w in enumerate(words):
        w["e"] = words[i + 1]["s"] if i + 1 < len(words) else t
    return max(t + 0.6, 12.5), words  # platform minimum we use: 12 s


def emoji_img(ch, size):
    f = ImageFont.truetype(EMOJI_FONT, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor="mm")
    bb = im.getbbox() or (0, 0, 160, 160)
    im = im.crop(bb)
    r = size / max(im.size)
    return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)


def emoji_group(text, size):
    parts = [emoji_img(c, size) for c in split_emoji(text)][:3]
    if len(parts) == 1:
        return parts[0]
    sz = int(size * (0.8 if len(parts) == 2 else 0.62))
    parts = [emoji_img(c, sz) for c in split_emoji(text)][:3]
    gap = 30
    wd = sum(p.width for p in parts) + gap * (len(parts) - 1)
    out = Image.new("RGBA", (wd, max(p.height for p in parts)), (0, 0, 0, 0))
    x = 0
    for i, p in enumerate(parts):
        out.alpha_composite(p, (x, (out.height - p.height) // 2 + (-25 if i % 2 else 0) if out.height > p.height + 30 else 0))
        x += p.width + gap
    return out


def split_emoji(s):
    out, cur = [], ""
    for ch in s:
        if cur and (ch in "‍️" or cur.endswith("‍") or 0x1F3FB <= ord(ch) <= 0x1F3FF):
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ch
    if cur:
        out.append(cur)
    return [c for c in out if c.strip()]


def background(theme, seed):
    c1, c2 = THEMES.get(theme, THEMES["red"])
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H * 0.42) / H) ** 2 * 0.9)
    k = np.clip(d / 0.75, 0, 1)[..., None]
    img = (np.array(c1) * (1 - k) + np.array(c2) * k)
    rng = np.random.default_rng(seed)
    for _ in range(9):  # soft vertical light streaks
        cx, wdt = rng.uniform(0, W), rng.uniform(25, 90)
        img += (np.exp(-((x - cx) / wdt) ** 2) * rng.uniform(6, 18))[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def text_layer(word, hl, font_size=104):
    f = ImageFont.truetype(FONT, font_size)
    color = YELLOW if hl else (255, 255, 255)
    word = word.upper() if hl else word
    bb = f.getbbox(word, stroke_width=10)
    while bb[2] - bb[0] > W - 120 and font_size > 50:
        font_size -= 6
        f = ImageFont.truetype(FONT, font_size)
        bb = f.getbbox(word, stroke_width=10)
    im = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), word, font=f, fill=color,
                            stroke_width=10, stroke_fill=(0, 0, 0))
    return im


def render(script, out_path):
    lines = script["lines"]
    work = "/tmp/reel_work/" + script.get("id", "x")
    os.makedirs(work, exist_ok=True)
    wav = os.path.join(work, "voice.wav")
    total, words = tts(lines, wav)
    seed = sum(map(ord, script.get("id", "x")))
    bg = background(script.get("theme", "red"), seed)
    rng = random.Random(seed)
    dust = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1, 3.2), rng.uniform(8, 30), rng.uniform(40, 140)) for _ in range(90)]
    handle_f = ImageFont.truetype(FONT, 34)
    emojis = [emoji_group(l.get("emoji", "🤯"), 430) for l in lines]
    line_start = {}
    for w in words:
        line_start.setdefault(w["line"], w["s"])
    hl_sets = [set(h.lower().strip(".,!?") for h in l.get("hl", [])) for l in lines]
    tcache = {}
    n = int(total * FPS)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", wav,
                           "-filter_complex", "[1:a]apad,volume=1.6[v];anoisesrc=d=%f:c=brown:a=0.012,lowpass=f=400[n];[v][n]amix=inputs=2:duration=first[a]" % total,
                           "-map", "0:v", "-map", "[a]", "-t", f"{total:.2f}", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out_path],
                          stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        fr = bg.copy()
        d = ImageDraw.Draw(fr)
        for (x, y, r, sp, a) in dust:
            yy = (y - sp * t) % H
            d.ellipse((x - r, yy - r, x + r, yy + r), fill=(255, 230, 200, int(a)))
        cur = max([w for w in words if w["s"] <= t] or [words[0]], key=lambda w: w["s"])
        li = cur["line"]
        em = emojis[li]
        age = t - line_start.get(li, 0)
        sc = 1.0 + 0.12 * math.exp(-age * 7) * math.cos(age * 18) if age < 0.8 else 1.0
        sc *= min(1.0, 0.55 + age * 4) if age >= 0 else 1
        bob = math.sin(t * 2.2) * 14
        e2 = em.resize((max(1, int(em.width * sc)), max(1, int(em.height * sc))), Image.LANCZOS)
        sh = Image.new("RGBA", e2.size, (0, 0, 0, 0))
        sh.putalpha(e2.getchannel("A").point(lambda v: v * 0.45))
        sh = sh.filter(ImageFilter.GaussianBlur(18))
        ex, ey = (W - e2.width) // 2, int(H * 0.40 - e2.height / 2 + bob)
        fr.alpha_composite(sh, (ex + 10, ey + 34))
        fr.alpha_composite(e2, (ex, ey))
        key = (cur["w"], cur["w"].lower().strip(".,!?\"'") in hl_sets[li])
        if key not in tcache:
            tcache[key] = text_layer(*key)
        tl = tcache[key]
        wage = t - cur["s"]
        ts = min(1.0, 0.85 + wage * 3)
        tl2 = tl.resize((int(tl.width * ts), int(tl.height * ts))) if ts < 1 else tl
        fr.alpha_composite(tl2, ((W - tl2.width) // 2, int(H * 0.69 - tl2.height / 2)))
        d = ImageDraw.Draw(fr)
        d.text((W // 2, int(H * 0.86)), HANDLE, font=handle_f, fill=(255, 255, 255, 200), anchor="mm")
        d.rectangle((0, H - 14, int(W * t / total), H), fill=YELLOW + (255,))
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit("ffmpeg failed")
    return total


if __name__ == "__main__":
    sc = json.load(open(sys.argv[1]))
    dur = render(sc, sys.argv[2])
    print(f"ok {sys.argv[2]} {dur:.1f}s")
