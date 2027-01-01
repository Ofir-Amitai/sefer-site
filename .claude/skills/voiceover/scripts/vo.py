"""Local voice-over: narration script -> audio, subtitles, and a finished video."""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile
from pathlib import Path

HOME = Path(os.environ["VOICEOVER_HOME"])
HERE = Path(__file__).resolve().parent
MODELS = HOME / "models"
EN_VOICE, EN_SPEED = "af_heart", 0.95
GAP = 0.35  # silence between untimed lines, seconds
NIKUD = "\u05b0-\u05bd\u05bf\u05c1\u05c2\u05c7"
MAX_CHARS = {"en": 400, "he": 200}
GOOD_TAKE = 0.98  # share of letters the transcriber must get back before a new Hebrew line stops being re-recorded


def die(msg):
    sys.exit(f"vo: {msg}")


def ffmpeg(*args, capture=False):
    import imageio_ffmpeg
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-nostdin", *map(str, args)]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if r.returncode and not capture:
        die("ffmpeg failed:\n" + r.stderr[-1500:])
    return r.stderr


# ---------- narration script ----------

def read_script(path):
    """One spoken line per text line; '#' starts a comment; optional [m:ss] or [m:ss.s] start time."""
    lines = []
    for n, raw in enumerate(Path(path).read_text(encoding="utf-8-sig").splitlines(), 1):
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        m = re.match(r"\[(\d+):(\d{1,2}(?:\.\d+)?)\]\s*(.*)", raw)
        start = int(m[1]) * 60 + float(m[2]) if m else None
        text = m[3] if m else raw
        if text:
            lines.append({"n": n, "start": start, "text": text})
    if not lines:
        die(f"{path} has no spoken lines")
    return lines


def pronunciations(script):
    p = Path(script).parent / "pronunciations.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def respell(text, table, lang):
    for word, spoken in (table.get(lang) or {}).items():
        text = re.sub(rf"(?<![A-Za-z0-9]){re.escape(word)}(?![A-Za-z0-9])", lambda _: spoken, text)
    return text


def check_lines(lines, lang):
    bad = []
    for l in lines:
        if len(l["say"]) > MAX_CHARS[lang] * (1.6 if lang == "he" else 1):
            bad.append(f"line {l['n']}: too long, split it (about {MAX_CHARS[lang]} characters at most)")
        if lang == "he" and (m := re.findall(r"[A-Za-z]+|\d[\d.,:%]*", l["say"])):
            bad.append(f"line {l['n']}: write in Hebrew letters: {', '.join(m)}")
    if bad:
        die("fix the script first:\n  " + "\n  ".join(bad))


def he(tool, payload):
    """Run a tool in the Hebrew environment; JSON in, JSON out."""
    py = HOME / "he/bin/python"
    if not py.exists():
        die(f"Hebrew is not installed; run: bash {HERE.parent}/install.sh")
    env = {**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "TOKENIZERS_PARALLELISM": "false"}
    with tempfile.TemporaryDirectory() as d:
        i, o = Path(d, "in.json"), Path(d, "out.json")
        i.write_text(json.dumps(payload), encoding="utf-8")
        if subprocess.run([py, HERE / "hebrew.py", tool, i, o], env=env).returncode:
            die(f"Hebrew step '{tool}' failed (see above)")
        return json.loads(o.read_text(encoding="utf-8"))


def prepare(script, lang):
    """Add 'say' (what the voice is given) to every line."""
    lines, table = read_script(script), pronunciations(script)
    for l in lines:
        l["say"] = respell(l["text"], table, lang)
    check_lines(lines, lang)
    if lang == "he":
        todo = [l for l in lines if not re.search(f"[{NIKUD}]", l["text"])]
        if todo:
            keep = list((table.get("he") or {}).values())
            for l, s in zip(todo, he("nikud", {"lines": [l["say"] for l in todo], "keep": keep})):
                l["say"] = s
    return lines


# ---------- commands ----------

def cmd_nikud(a):
    said = {l["n"]: l["say"] for l in prepare(a.script, "he")}
    out = []
    for n, raw in enumerate(Path(a.script).read_text(encoding="utf-8-sig").splitlines(), 1):
        stamp = re.match(r"\s*(\[[\d:.]+\]\s*)?", raw)[0]
        out.append(stamp + said[n] if n in said else raw)
    src = Path(a.script)
    dst = src.with_name(src.stem + ".nikud" + src.suffix)
    dst.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote {dst}: fix any vowel marks there, then run `say` on that file.")


def english(jobs):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(str(MODELS / "kokoro/kokoro-v1.0.onnx"), str(MODELS / "kokoro/voices-v1.0.bin"))
    for j in jobs:
        audio, sr = k.create(j["text"], voice=EN_VOICE, speed=EN_SPEED, lang="en-us")
        sf.write(j["out"], audio, sr)


def reference_clip():
    """The Hebrew voice copies this English sample, so both languages share one speaker."""
    ref = MODELS / "reference-af_heart.wav"
    if not ref.exists():
        tmp = ref.with_name("reference.tmp.wav")
        english([{"out": str(tmp), "text": "Welcome, and thank you for joining me today. In the next few minutes we will "
                  "walk through the main screens together, one step at a time, and see how everything connects."}])
        tmp.replace(ref)
    return str(ref)


def sounds_sample(asked):
    """Whose pronunciation the Hebrew voice copies (--sounds): a recording of a person, or None for the voice's own."""
    if asked == "none":
        return None
    path = Path(asked) if asked else HOME / "sounds-he.wav"
    if asked and not path.is_file():
        die(f"not found: {asked}")
    return str(path.resolve()) if path.is_file() else None


def similarity(said, heard):
    from difflib import SequenceMatcher
    return SequenceMatcher(None, letters(said), letters(heard), autojunk=False).ratio()


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def cmd_say(a):
    lines = prepare(a.script, a.lang)
    out = Path(a.out or Path(a.script).with_suffix("")).resolve()
    (out / "lines").mkdir(parents=True, exist_ok=True)

    takes_file = out / "takes.json"  # text -> take number, so a retake survives later runs
    takes = json.loads(takes_file.read_text(encoding="utf-8")) if takes_file.exists() else {}
    if a.retake:
        wanted = {int(x) for x in a.retake.split(",")}
        if missing := wanted - {l["n"] for l in lines}:
            die(f"no spoken line at {sorted(missing)}")

    sounds = sounds_sample(a.sounds) if a.lang == "he" else None
    voice_id = f"{EN_VOICE}|{EN_SPEED}" + (f"|{hashlib.sha256(Path(sounds).read_bytes()).hexdigest()[:8]}" if sounds else "")

    def wav_of(l, take):
        key = hashlib.sha256(f"{a.lang}|{voice_id}|{take}|{l['say']}".encode()).hexdigest()[:12]
        return out / "lines" / f"{key}.wav"

    def record(todo):  # [(line, take)]; a take already on disk is reused
        jobs = {str(wav_of(l, t)): {"text": l["say"], "out": str(wav_of(l, t)), "seed": t} for l, t in todo if not wav_of(l, t).exists()}
        if jobs:
            he("speak", {"jobs": list(jobs.values()), "ref": reference_clip(), "sounds": sounds}) if a.lang == "he" else english(list(jobs.values()))

    if a.retake:  # a new performance: past every take already recorded
        for l in {l["say"]: l for l in lines if l["n"] in wanted}.values():
            take = takes.get(l["say"], 0) + 1
            while wav_of(l, take).exists():
                take += 1
            takes[l["say"]] = take

    new = list({l["say"]: l for l in lines if not wav_of(l, takes.get(l["say"], 0)).exists()}.values())
    print(f"{len(lines)} lines, {len(new)} to record")
    record([(l, takes.get(l["say"], 0)) for l in new])

    if a.lang == "he" and new and a.tries > 1:  # keep, per new line, the take the transcriber understands best
        best, todo = {}, [(l, takes.get(l["say"], 0)) for l in new]
        for attempt in range(a.tries):
            heard = he("listen", {"wavs": [str(wav_of(l, t)) for l, t in todo]})
            for (l, t), h in zip(todo, heard):
                score = similarity(l["say"], h)
                if score > best.get(l["say"], (-1,))[0]:
                    best[l["say"]] = (score, t)
            todo = [(l, t + 1) for l, t in todo if best[l["say"]][0] < GOOD_TAKE]
            if not todo or attempt == a.tries - 1:
                break
            print(f"  recording lines {','.join(str(l['n']) for l, _ in todo)} again")
            record(todo)
        takes.update({say: take for say, (_, take) in best.items()})

    takes_file.write_text(json.dumps(takes, ensure_ascii=False, indent=1), encoding="utf-8")
    for l in lines:
        l["wav"] = wav_of(l, takes.get(l["say"], 0))

    assemble(out, lines, a.lang)


def assemble(out, lines, lang):
    """Join the recorded lines into narration.wav, .json and .srt."""
    import numpy as np, soundfile as sf
    clock, parts, timing, sr = 0.0, [], [], 24000
    for i, l in enumerate(lines):
        audio, rate = sf.read(l["wav"], dtype="float32")
        assert rate == sr, (l["wav"], rate)
        start = l["start"] if l["start"] is not None else (clock + GAP if i else 0.0)
        if i and start < clock:
            print(f"  line {l['n']}: previous line runs {clock - start:.1f}s past its start time; pushed back")
            start = clock + 0.1
        parts.append((start, audio))
        clock = start + len(audio) / sr
        timing.append({"line": l["n"], "asked": l["start"], "start": round(start, 3), "end": round(clock, 3),
                       "text": l["text"], "say": l["say"], "wav": l["wav"].name})
    mix = np.zeros(int(clock * sr) + sr // 4, dtype="float32")
    for start, audio in parts:
        i = int(start * sr)
        mix[i:i + len(audio)] += audio
    raw = out / "raw.wav"
    sf.write(raw, mix, sr)
    ffmpeg("-y", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", 48000, "-c:a", "pcm_s16le", out / "narration.wav")
    raw.unlink()
    (out / "narration.json").write_text(json.dumps({"lang": lang, "lines": timing}, ensure_ascii=False, indent=1), encoding="utf-8")
    subs = (f"{i}\n{stamp(t['start'])} --> {stamp(t['end'])}\n{re.sub(f'[{NIKUD}]', '', t['text'])}\n" for i, t in enumerate(timing, 1))
    (out / "narration.srt").write_text("\n".join(subs), encoding="utf-8")
    print(f"Wrote {out}/narration.wav ({clock:.1f}s) and narration.srt")


def recorded(folder):
    out = Path(folder).resolve()
    if not (out / "narration.json").exists():
        die(f"{folder} has no narration.json; run `say` first")
    info = json.loads((out / "narration.json").read_text(encoding="utf-8"))
    if info["lang"] != "he":
        die("this step is for Hebrew only")
    return out, info


def letters(s):
    return " ".join(re.sub(r"[^א-ת ]", "", re.sub(r"[-־]", " ", s)).split())


def cmd_trim(a):
    paths = [Path(p).resolve() for p in a.paths]
    if folder := len(paths) == 1 and paths[0].is_dir():
        out, info = recorded(paths[0])
        if any("asked" not in t for t in info["lines"]):
            die("this folder was recorded by an older version; run `say` again first (it reuses the recorded lines)")
        paths = [out / "lines" / t["wav"] for t in info["lines"]]
    if missing := [str(p) for p in paths if not p.is_file()]:
        die(f"not found: {', '.join(missing)}")
    unique = list(dict.fromkeys(map(str, paths)))
    done = dict(zip(unique, he("trim", {"wavs": unique})))
    for i, p in enumerate(paths):
        r = done[str(p)]
        name = f"line {info['lines'][i]['line']}" if folder else p.name
        note = f"  heard \"{r['last']}\" last: listen to it" if folder and letters(r["last"]) != letters(info["lines"][i]["say"]).split()[-1] else ""
        print(f"  {name}  {r['before']:.2f}s -> {r['after']:.2f}s{note}")
    if folder:
        assemble(out, [{"n": t["line"], "start": t["asked"], "text": t["text"], "say": t["say"], "wav": out / "lines" / t["wav"]}
                       for t in info["lines"]], "he")


def cmd_check(a):
    out, info = recorded(a.dir)
    heard = he("listen", {"wavs": [str(out / "lines" / t["wav"]) for t in info["lines"]]})
    weak = []
    for t, h in zip(info["lines"], heard):
        score = similarity(t["say"], h)
        if score < 0.9:
            weak.append(t["line"])
        print(f"{'  ok ' if score >= 0.9 else 'WEAK '} line {t['line']}  {score:.0%}")
        if score < 0.9:
            print(f"      script: {letters(t['say'])}\n      heard:  {h}")
    print(f"Listen to lines {','.join(map(str, weak))}; re-record with: say ... --retake {','.join(map(str, weak))}" if weak else "All lines understood.")


def probe(path):
    log = ffmpeg("-i", path, capture=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log)
    if not m:
        die(f"cannot read {path}")
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]), "Audio:" in log


def cmd_mux(a):
    video, voice, out = Path(a.video), Path(a.narration), Path(a.output)
    if out.resolve() == video.resolve():
        die("the output must be a new file")
    vlen, has_audio = probe(video)
    alen, _ = probe(voice)
    args, vcodec = ["-y", "-i", video, "-i", voice], ["-c:v", "copy"]
    filters, vmap = [], "0:v:0"
    if alen > vlen + 0.05:
        if not a.extend:
            die(f"narration ({alen:.1f}s) is longer than the video ({vlen:.1f}s); shorten it or add --extend to hold the last frame")
        filters.append(f"[0:v:0]tpad=stop_mode=clone:stop_duration={alen - vlen:.3f}[v]")
        vmap, vcodec = "[v]", ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p"]
    if a.keep_audio and has_audio:
        filters.append(f"[0:a:0]volume={a.keep_audio}[bg];[1:a]apad[vo];[bg][vo]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.9:level=0[a]")
    else:
        filters.append("[1:a]apad[a]")
    ffmpeg(*args, "-filter_complex", ";".join(filters), "-map", vmap, "-map", "[a]", *vcodec,
           "-c:a", "aac", "-b:a", "192k", "-t", f"{max(vlen, alen):.3f}", "-movflags", "+faststart", out)
    print(f"Wrote {out} ({probe(out)[0]:.1f}s)")


def cmd_selftest(a):
    d = HOME / "selftest"
    d.mkdir(exist_ok=True)
    (d / "en.txt").write_text("Hello. This voice runs entirely on your own computer.\nNothing you write leaves the machine.\n", encoding="utf-8")
    cmd_say(argparse.Namespace(script=d / "en.txt", lang="en", out=None, retake=None))
    ffmpeg("-y", "-f", "lavfi", "-i", "color=c=0x203040:s=640x360:r=25:d=10", "-c:v", "libx264", "-pix_fmt", "yuv420p", d / "blank.mp4")
    cmd_mux(argparse.Namespace(video=d / "blank.mp4", narration=d / "en/narration.wav", output=d / "en.mp4", keep_audio=None, extend=False))
    if (HOME / "he/bin/python").exists():
        (d / "he.txt").write_text("שלום, הקול הזה פועל כולו על המחשב שלך.\nשום דבר שכתבת לא יוצא ממנו.\n", encoding="utf-8")
        cmd_say(argparse.Namespace(script=d / "he.txt", lang="he", out=None, retake=None))
        cmd_trim(argparse.Namespace(paths=[d / "he"]))
        cmd_check(argparse.Namespace(dir=d / "he"))
    print(f"\nInstalled. Listen to the samples in {d}")


p = argparse.ArgumentParser(prog="vo", description=__doc__)
s = p.add_subparsers(required=True, metavar="command")
c = s.add_parser("nikud", help="add vowel marks to a Hebrew script, in a new file you can correct")
c.add_argument("script"); c.set_defaults(f=cmd_nikud)
c = s.add_parser("say", help="record a script: narration.wav, narration.srt and one file per line")
c.add_argument("script"); c.add_argument("--lang", choices=["en", "he"], required=True)
c.add_argument("--out", help="output folder (default: the script's path without its extension)")
c.add_argument("--sounds", metavar="WAV", help="Hebrew: copy this person's pronunciation (default: sounds-he.wav in the engine folder, if there; 'none' to skip)")
c.add_argument("--tries", type=int, default=4, help="Hebrew: takes per new line until the transcript matches")
c.add_argument("--retake", metavar="N,N", help="re-record these script line numbers (Hebrew: a new performance)")
c.set_defaults(f=cmd_say)
c = s.add_parser("trim", help="cut stray sounds after the last word of each Hebrew line, then rebuild the narration")
c.add_argument("paths", nargs="+", help="a `say` output folder, or loose WAV files (cut in place)"); c.set_defaults(f=cmd_trim)
c = s.add_parser("check", help="transcribe Hebrew narration and flag lines that were not understood")
c.add_argument("dir"); c.set_defaults(f=cmd_check)
c = s.add_parser("mux", help="put narration on a video, in a new file")
c.add_argument("video"); c.add_argument("narration"); c.add_argument("output")
c.add_argument("--keep-audio", type=float, metavar="VOL", help="mix in the video's own sound at this volume, e.g. 0.15")
c.add_argument("--extend", action="store_true", help="hold the last frame if the narration is longer")
c.set_defaults(f=cmd_mux)
c = s.add_parser("selftest", help="record samples and check the installation"); c.set_defaults(f=cmd_selftest)

if __name__ == "__main__":
    a = p.parse_args()
    a.f(a)
