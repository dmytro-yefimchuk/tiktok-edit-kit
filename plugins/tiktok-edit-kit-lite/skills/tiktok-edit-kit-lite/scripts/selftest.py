"""selftest.py — proves the tools work on this machine. Builds an 8 s test video with KNOWN cuts, flashes, a black dip
and a 120 BPM click track, then checks that beatgrid.py, analyze.py and verify.py find exactly those.
    python3 -I scripts/selftest.py        (needs ffmpeg + numpy; writes into a temp folder, deletes it after)"""
try:                                                       # Windows pipes default to cp1252: print UTF-8 everywhere
    _sys.stdout.reconfigure(encoding="utf-8"); _sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass
# ── friendly preflight: say what's missing and how to fix it, instead of a traceback
import shutil as _sh, sys as _sys
if not (_sh.which("ffmpeg") and _sh.which("ffprobe")):
    _sys.exit("ffmpeg / ffprobe not found. Run:  node scripts/doctor.mjs   (it prints the install command for your system)")
try:
    import numpy  # noqa: F401
except ImportError:
    _sys.exit("numpy is missing. Run:  node scripts/doctor.mjs   (it prints the install command that works for your Python)")
import os, sys, json, shutil, tempfile, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
W, H, N, FPS, SR = 360, 640, 240, 30, 44100
CUTS, FLASHES, DIP = [30, 90, 150, 210], [60, 120], (180, 182)     # flash frames also start a new shot
tmp = tempfile.mkdtemp(prefix="tek-selftest-"); vid = os.path.join(tmp, "test.mp4")
results = []
def check(name, cond, detail=""):
    results.append((name, bool(cond), detail)); print(f"  {'PASS' if cond else 'FAIL'}  {name}  {detail}")
try:
    # ── video: a different noise texture per shot, flashes are white frames, the dip is black
    rng = np.random.default_rng(7); bounds = sorted(CUTS + FLASHES); shot_of = np.searchsorted(bounds, np.arange(N), side="right")
    tex = [(rng.random((H // 8, W // 8, 3)) * 200 + 30).repeat(8, 0).repeat(8, 1).astype(np.uint8) for _ in range(len(bounds) + 1)]
    frames = bytearray()
    for f in range(N):
        img = tex[shot_of[f]]
        if f in FLASHES: img = np.full_like(img, 245)
        if DIP[0] <= f <= DIP[1]: img = np.zeros_like(img)
        frames += img.tobytes()
    # ── audio: 120 BPM clicks (a beat every 15 frames), 8 s
    t = np.arange(int(SR * N / FPS)) / SR; a = np.zeros_like(t, dtype=np.float32)
    for b in np.arange(0, N / FPS, 0.5):
        i = int(b * SR); n = int(0.03 * SR); a[i:i + n] += (np.sin(2 * np.pi * 1000 * t[:n]) * np.exp(-t[:n] * 120)).astype(np.float32) * 0.8
    wav = os.path.join(tmp, "a.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", wav], input=a.tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                    "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", vid], input=bytes(frames), check=True)
    print("tools:")
    # ── beatgrid
    r = subprocess.run([PY, "-I", os.path.join(HERE, "beatgrid.py"), wav], capture_output=True, text=True, encoding="utf-8", errors="replace")
    check("beatgrid runs", r.returncode == 0, r.stderr.strip()[-200:])
    bpm = float(r.stdout.split("tempo ≈ ")[1].split(" ")[0]) if "tempo ≈ " in r.stdout else 0
    check("beatgrid tempo ≈ 120 BPM", abs(bpm - 120) < 3, f"got {bpm}")
    # the last click is at 7.5 s; trailing silence must NOT count (TikTok loops when the sound ends) → 226 frames
    check("beatgrid length = last sound (226 frames)", "226 frames" in r.stdout, r.stdout.split("\n")[1] if "\n" in r.stdout else "")
    # ── analyze
    out = os.path.join(tmp, "an")
    if not os.path.exists(os.path.join(HERE, "analyze.py")):
        print("  (analyze.py not in this edition: skipped)"); r = None
    else: r = subprocess.run([PY, "-I", os.path.join(HERE, "analyze.py"), vid, "-o", out], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r is not None: check("analyze runs", r.returncode == 0, r.stderr.strip()[-300:])
    if r is not None and r.returncode == 0:
        A = json.load(open(os.path.join(out, "analysis.json"), encoding="utf-8"))
        ev = A["events"]; fl = [e["frame"] for e in ev if e["type"] == "flash"]; cuts = [e["frame"] for e in ev if e["type"] == "cut"]
        dips = [e for e in ev if e["type"] == "dip"]
        check("flashes found at 60, 120", all(any(abs(x - f) <= 1 for x in fl) for f in FLASHES) and len(fl) == 2, f"got {fl}")
        check("cuts found at 30, 90, 150, 210", all(any(abs(x - c) <= 1 for x in cuts) for c in CUTS), f"got {cuts}")
        check("black dip found at 180", any(abs(d["frame"] - DIP[0]) <= 1 for d in dips), f"got {[d['frame'] for d in dips]}")
        check("tempo from the video's audio", A.get("sound") and abs(A["sound"]["bpm"] - 120) < 3, f"got {A.get('sound', {}) and A['sound']['bpm']}")
        for f in ("report.md", "shots.jpg", "events.jpg", "timeline.png", "palette.png"):
            check(f"analyze wrote {f}", os.path.exists(os.path.join(out, f)))
    # ── verify
    r = subprocess.run([PY, "-I", os.path.join(HERE, "verify.py"), vid, "--hits", "60,120", "--length-frames", "240", "--cut-loop"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    check("verify: length + flashes", r.returncode == 0 and "ALL OK" in r.stdout, r.stdout.strip().split("\n")[-1] if r.stdout else r.stderr[-200:])
    # ── probe: a word filled with the frame's negative, a glyph that grows in two hard steps, a locked camera
    if os.path.exists(os.path.join(HERE, "probe.py")):
        PW, PH, PN = 640, 360, 90
        yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
        bg = np.stack([128 + 100 * np.sin(xx / 40), 128 + 100 * np.sin(yy / 30 + 1), 128 + 100 * np.cos((xx + yy) / 50)], 2)
        word = np.zeros((PH, PW), bool)
        for k in range(3): word[110:200, 120 + k * 110:190 + k * 110] = True; word[130:180, 140 + k * 110:170 + k * 110] = False
        pv = os.path.join(tmp, "probe.mp4"); fr = bytearray()
        for f in range(PN):
            m = word.copy() if f < 30 else np.zeros_like(word)
            if f >= 30:
                r = 30 if f < 50 else (40 if f < 70 else 52)                       # steps at 50 and 70
                cy, cx = 220, 400; m[cy - r:cy + r, cx - r:cx + r] = True; m[cy - r // 2:cy + r // 2, cx - r // 2:cx + r // 2] = False
            img = bg.copy(); img[m] = 255 - img[m]; fr += np.clip(img, 0, 255).astype(np.uint8).tobytes()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{PW}x{PH}", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", pv], input=bytes(fr), check=True)
        po = os.path.join(tmp, "probe-out")
        r = subprocess.run([PY, "-I", os.path.join(HERE, "probe.py"), pv, "-o", po, "--no-person"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        check("probe runs", r.returncode == 0, r.stderr.strip()[-300:])
        if r.returncode == 0:
            P = json.load(open(os.path.join(po, "probe.json"), encoding="utf-8")); E = P["elements"]
            check("probe: the word's fill is the negative", any("negative" in (e["fill"] or "") and (e["on"] or [99])[0] <= 5 for e in E), str([(e["box"], e["fill"]) for e in E]))
            steps = sorted({s_ for e in E for s_ in (e.get("steps") or [])})
            check("probe: glyph steps at 50 and 70", any(abs(s_ - 50) <= 1 for s_ in steps) and any(abs(s_ - 70) <= 1 for s_ in steps), f"got {steps}")
            check("probe: camera locked", all(sh["camera"]["move"] in ("locked", "too short to tell") for sh in P["shots"]), str([sh["camera"]["move"] for sh in P["shots"]]))
    # ── depthtext block: builds a project from a tiny clone.json (no render, no cut-out)
    dt = os.path.join(os.path.dirname(HERE), "styles", "depthtext", "build.py")
    if os.path.exists(dt):
        ph = os.path.join(tmp, "photo.jpg"); pj = os.path.join(tmp, "dt"); os.makedirs(pj, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360", "-frames:v", "1", ph], check=True)
        cj = os.path.join(tmp, "clone.json")
        json.dump({"size": [640, 360], "length_frames": 60, "shots": [
            {"start": 0, "end": 30, "photo": ph, "word": "SKY", "box": [0.1, 0.2, 0.9, 0.5]},
            {"start": 30, "end": 60, "photo": ph, "glyph": "ろ", "box": [0.4, 0.3, 0.6, 0.7], "steps": [[45, 1.3, 0, 0]]}]}, open(cj, "w", encoding="utf-8"))
        r = subprocess.run([PY, "-I", dt, cj, pj], capture_output=True, text=True, encoding="utf-8", errors="replace")
        ok = r.returncode == 0 and os.path.exists(os.path.join(pj, "index.html")) and os.path.exists(os.path.join(pj, "compositions", "depth.html"))
        check("depthtext block builds a project", ok, (r.stdout + r.stderr).strip()[-300:])
    # ── anime block: stylecopy analyze → flight.py puts the clip's hero where the reference's hero is, at its size, through a
    #    cut; a scene cut inside a clip window is reported (numpy-only path, small size)
    if os.path.exists(os.path.join(HERE, "flight.py")):
        RS, RN = 288, 60; ry, rx = np.mgrid[0:RS, 0:RS].astype(np.float32)
        def tex(seed, h, w):
            g = np.random.default_rng(seed).random((h // 16 + 1, w // 16 + 1)) * 120 + 40
            return np.repeat(np.repeat(g, 16, 0), 16, 1)[:h, :w]
        rv = os.path.join(tmp, "aref.mp4"); fr = bytearray(); T0, T1 = tex(1, RS * 2, RS * 2), tex(2, RS * 2, RS * 2)
        for f in range(RN):
            z = 1.0 + f / 29 if f < 30 else 2.0 + (f - 30) / 29 * 1.0            # hero 40 → 80 px (shot 1), 80 → 120 (shot 2)
            base = T0 if f < 30 else T1; zz = z if f < 30 else z / 2.0
            sx = ((rx - RS / 2) / zz + RS).astype(int).clip(0, RS * 2 - 1); sy = ((ry - RS / 2) / zz + RS).astype(int).clip(0, RS * 2 - 1)
            img = np.repeat(base[sy, sx][..., None], 3, 2); disk = (rx - RS / 2) ** 2 + (ry - RS / 2) ** 2 < (20 * z) ** 2
            img[disk] = (230, 30, 30); fr += img.astype(np.uint8).tobytes()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RS}x{RS}", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", rv], input=bytes(fr), check=True)
        md = os.path.join(tmp, "media"); os.makedirs(md, exist_ok=True); cv_ = os.path.join(md, "clip.mp4"); fr = bytearray()
        cy_, cx_ = np.mgrid[0:360, 0:640].astype(np.float32)
        for f in range(90):                                                      # hero r=20 at (0.3, 0.45); hard cut at 1.5 s
            img = np.repeat(tex(3 if f < 45 else 4, 360, 640)[..., None], 3, 2)
            if f < 45: img[(cx_ - 192) ** 2 + (cy_ - 162) ** 2 < 20 ** 2] = (230, 30, 30)
            fr += img.astype(np.uint8).tobytes()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "640x360", "-r", "30", "-i", "-",
                        "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", cv_], input=bytes(fr), check=True)
        sj = os.path.join(tmp, "shots.json"); json.dump({"length": RN, "size": [RS, RS], "shots": [{"start": 0, "frames": 30}, {"start": 30, "frames": 30}]}, open(sj, "w"))
        stj = os.path.join(tmp, "style.json")
        r = subprocess.run([PY, "-I", os.path.join(HERE, "stylecopy.py"), "analyze", rv, "--shots", sj, "-o", stj], capture_output=True, text=True, encoding="utf-8", errors="replace")
        check("stylecopy analyze runs", r.returncode == 0, r.stderr.strip()[-300:])
        if r.returncode == 0:
            ST_ = json.load(open(stj)); z1 = float(np.exp(ST_["shots"][0]["lz"][-1]))
            check("stylecopy: the reference's push measured (×2 in shot 1)", abs(z1 - 1.97) < 0.25, f"got ×{z1:.2f}")
            aj = os.path.join(tmp, "anchors.json")
            json.dump({"ref": {"0": {"0": [0.5, 0.5, 40 / RS], "29": [0.5, 0.5, 80 / RS]}, "30": {"30": [0.5, 0.5, 80 / RS], "59": [0.5, 0.5, 120 / RS]}},
                       "pick": {"0": {"src": "clip.mp4", "t": 0.0, "keys": {"0": [0.3, 0.45, 40 / 360]}},
                                "30": {"src": "clip.mp4", "t": 1.0, "keys": {"0": [0.3, 0.45, 40 / 360]}}}}, open(aj, "w"))
            ov = os.path.join(tmp, "aflight.mp4"); rp = os.path.join(tmp, "flight.md")
            r = subprocess.run([PY, "-I", os.path.join(HERE, "flight.py"), stj, aj, "--media", md, "-o", ov, "--size", "288", "--no-look", "--report", rp],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            check("flight.py renders the reference's length", r.returncode == 0 and "60 frames = the reference" in r.stdout, (r.stdout + r.stderr).strip()[-300:])
            if r.returncode == 0:
                raw = subprocess.run(["ffmpeg", "-v", "error", "-i", ov, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                O_ = np.frombuffer(raw, np.uint8).reshape(-1, RS, RS, 3).astype(np.int16); errs = []
                for f, want in ((3, 40 * (1 + 3 / 29)), (26, 40 * (1 + 26 / 29)), (34, 40 * (2 + 4 / 29))):
                    m = (O_[f, ..., 0] > 150) & (O_[f, ..., 1] < 90); ys, xs = np.nonzero(m)
                    if len(xs) < 20: errs.append(f"f{f}: no hero"); continue
                    d = 2 * np.sqrt(m.sum() / np.pi); c = (xs.mean() / RS, ys.mean() / RS)
                    if abs(d / want - 1) > 0.15 or abs(c[0] - 0.5) > 0.04 or abs(c[1] - 0.5) > 0.04: errs.append(f"f{f}: Ø{d:.0f} (want {want:.0f}) at ({c[0]:.2f},{c[1]:.2f})")
                check("flight: hero at the reference's place and size, through the cut", not errs, "; ".join(errs))
                check("flight: a scene cut inside a clip window is reported", "CLIP CUTS" in open(rp, encoding="utf-8").read())
            fs = subprocess.run([PY, "-I", os.path.join(HERE, "framesheet.py"), rv, ov, "--from", "25", "--to", "36", "-o", os.path.join(tmp, "fs.png")],
                                capture_output=True, text=True, encoding="utf-8", errors="replace")
            check("framesheet writes the every-frame sheet", fs.returncode == 0 and os.path.exists(os.path.join(tmp, "fs.png")), fs.stderr[-200:])
            an = subprocess.run([PY, "-I", os.path.join(HERE, "anchors.py"), "ref", rv, "--shots", sj, "-o", os.path.join(tmp, "anc")],
                                capture_output=True, text=True, encoding="utf-8", errors="replace")
            check("anchors.py writes ruler sheets", an.returncode == 0 and os.path.exists(os.path.join(tmp, "anc", "ref-01.png")), an.stderr[-200:])
finally:
    shutil.rmtree(tmp, ignore_errors=True)
# every script compiles under THIS Python (a 3.12-only f-string broke the kit on 3.11; stress.py caught it)
import py_compile as _pc, glob as _gl
_kit = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_bad = []
for _f in _gl.glob(os.path.join(_kit, "scripts", "*.py")) + _gl.glob(os.path.join(_kit, "styles", "*", "template", "*.py")) + _gl.glob(os.path.join(_kit, "styles", "*", "*.py")):
    try: compile(open(_f, encoding="utf-8").read(), _f, "exec")
    except SyntaxError as _e: _bad.append(f"{os.path.basename(_f)}:{_e.lineno}")
check("every script compiles on this Python", not _bad, ", ".join(_bad))

bad = [n for n, ok, _ in results if not ok]
print(f"\n{len(results) - len(bad)}/{len(results)} passed." + (" All good — the kit works on this machine." if not bad else " Failed: " + ", ".join(bad)))
if not bad:   # step 0 is "once per machine": a new session skips doctor + selftest when this marker holds the version
    try:
        import re as _re
        _kitd = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        _vf = os.path.join(_kitd, "VERSION")
        _v = _re.search(r"(\d+\.\d+\.\d+)", open(_vf, encoding="utf-8").read() if os.path.exists(_vf) else open(os.path.join(_kitd, "CHANGELOG.md"), encoding="utf-8").read())
        _d = os.path.join(os.path.expanduser("~"), ".cache", "tiktok-edit-kit"); os.makedirs(_d, exist_ok=True)
        open(os.path.join(_d, "setup-ok"), "w").write((_v.group(1) if _v else "?") + "\n")
    except Exception:
        pass
sys.exit(1 if bad else 0)
