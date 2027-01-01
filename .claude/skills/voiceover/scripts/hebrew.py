"""Hebrew steps, run by vo.py inside the Hebrew environment: nikud | speak | listen | trim."""
import json, logging, os, re, sys, warnings
from pathlib import Path

warnings.filterwarnings("ignore")
MODELS = Path(os.environ["VOICEOVER_HOME"]) / "models"
NIKUD = "\u05b0-\u05bd\u05bf\u05c1\u05c2\u05c7"


def nikud(req):
    import dicta_onnx.model as dm
    from dicta_onnx import Dicta
    from tokenizers import Tokenizer

    class LocalTokenizer:  # the package would fetch the tokenizer from the internet
        from_pretrained = staticmethod(lambda _: Tokenizer.from_file(str(MODELS / "dicta/tokenizer.json")))
    dm.Tokenizer = LocalTokenizer
    dicta = Dicta(str(MODELS / "dicta/dicta-1.0.int8.onnx"))
    out = []
    for line in req["lines"]:
        marked = dicta.add_diacritics(line)
        for word in req["keep"]:  # the model drops the marks given in pronunciations.json: put them back
            bare = re.sub(f"[{NIKUD}]", "", word)
            if bare != word:
                marked = re.sub("".join(re.escape(c) + f"[{NIKUD}]*" for c in bare), lambda _: word, marked)
        out.append(marked)
    return out


def load_voice(folder):
    """Same as ChatterboxMultilingualTTS.from_local, but from safetensors files only."""
    from chatterbox.models.s3gen import S3Gen
    from chatterbox.models.t3 import T3
    from chatterbox.models.t3.modules.t3_config import T3Config
    from chatterbox.models.tokenizers import MTLTokenizer, tokenizer
    from chatterbox.models.voice_encoder import VoiceEncoder
    from chatterbox import mtl_tts
    from safetensors.torch import load_file

    logging.disable(logging.WARNING)  # it reports the Chinese parts we left out
    tokenizer.add_hebrew_diacritics = lambda text: text  # nikud is already in the text
    keep_valid = mtl_tts.drop_invalid_tokens  # an out-of-range token crashes the decoder; the English class filters them too
    mtl_tts.drop_invalid_tokens = lambda tokens: (t := keep_valid(tokens))[t < 6561]
    parts = []
    for part, name in ((T3(T3Config.multilingual()), "t3_mtl23ls_v2"), (S3Gen(), "s3gen"), (VoiceEncoder(), "ve")):
        missing, extra = part.load_state_dict(load_file(folder / f"{name}.safetensors"), strict=False)
        missing = [k for k in missing if k not in ("tokenizer._mel_filters", "tokenizer.window")]  # built in code
        if missing or extra:
            sys.exit(f"{name}.safetensors does not match the model: missing {missing[:3]}, unexpected {extra[:3]}")
        parts.append(part.train(False))
    t3, s3gen, ve = parts
    return mtl_tts.ChatterboxMultilingualTTS(t3, s3gen, ve, MTLTokenizer(str(folder / "grapheme_mtl_merged_expanded_v1.json")), "cpu")


def speak(req):
    import soundfile as sf, torch
    voice = load_voice(MODELS / "chatterbox")
    voice.prepare_conditionals(req["ref"], exaggeration=0.5)
    if req.get("sounds"):  # the half that chooses the sounds (T3) copies this sample; the voice itself stays `ref`
        speaker = voice.conds.gen
        voice.prepare_conditionals(req["sounds"], exaggeration=0.5)
        voice.conds.gen = speaker
    for i, j in enumerate(req["jobs"], 1):
        print(f"  recording {i}/{len(req['jobs'])}", flush=True)
        torch.manual_seed(j["seed"])
        wav = voice.generate(j["text"], language_id="he", exaggeration=0.5, cfg_weight=0.5)
        tmp = j["out"] + ".tmp"
        sf.write(tmp, wav.squeeze(0).numpy(), voice.sr, format="WAV")
        os.replace(tmp, j["out"])
    return True


def load_ears():
    from faster_whisper import WhisperModel
    return WhisperModel(str(MODELS / "whisper-he"), device="cpu", compute_type="int8", local_files_only=True)


def listen(req):
    model = load_ears()
    return [" ".join(s.text.strip() for s in model.transcribe(w, language="he", beam_size=5)[0]) for w in req["wavs"]]


def sounds(audio, sr):
    """[start, end] seconds of each stretch of sound; pauses under 0.12 s do not split one."""
    import numpy as np
    hop, found = int(sr * 0.02), []
    for i in range(0, len(audio) - hop, hop):
        if 20 * np.log10(np.sqrt(np.mean(audio[i:i + hop] ** 2)) + 1e-7) > -42:
            t = i / sr
            if found and t - found[-1][1] < 0.12:
                found[-1][1] = t + 0.02
            else:
                found.append([t, t + 0.02])
    return found


def trim(req):
    """Cut each WAV, in place, after the sound its last word is in. The voice sometimes adds a stray sound or word there."""
    import numpy as np, soundfile as sf
    model, report = load_ears(), []
    for wav in req["wavs"]:
        audio, sr = sf.read(wav, dtype="float32")
        words = [w for s in model.transcribe(wav, language="he", word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]
        before = after = len(audio) / sr
        ends = [e for b, e in sounds(audio, sr) if words and b < (words[-1].start + words[-1].end) / 2]
        if ends and ends[-1] + 0.1 < before - 0.06:  # 0.06: a line trimmed earlier stays as it is
            fade = int(0.05 * sr)
            audio = audio[:int((ends[-1] + 0.1) * sr)].copy()
            audio[-fade:] *= np.linspace(1, 0, fade)
            audio = np.concatenate([audio, np.zeros(fade, "float32")])
            sf.write(wav + ".tmp", audio, sr, format="WAV")
            os.replace(wav + ".tmp", wav)
            after = len(audio) / sr
        report.append({"last": words[-1].word.strip() if words else "", "before": before, "after": after})
    return report


tool, src, dst = sys.argv[1:]
result = {"nikud": nikud, "speak": speak, "listen": listen, "trim": trim}[tool](json.loads(Path(src).read_text(encoding="utf-8")))
Path(dst).write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
