---
name: voiceover
description: Local AI voice-over for videos, in English and Hebrew. Use to narrate a video or demo, turn a script into speech or subtitles, or put a voice track on a video.
---

Everything runs on this computer (Apple Silicon Mac, macOS 14 or newer): no text or audio leaves it. Run `bash <this folder>/scripts/vo <command>`; `vo` with no arguments prints the usage. Exit code 3 means the engine is missing: tell the user to run `bash <this folder>/install.sh` (about 6 GB of downloads), and wait.

The engine and models live in `~/.local/share/voiceover`, shared by every project. The project keeps only its own content, in `voiceover/`: scripts, `pronunciations.json`, and output folders (git-ignore those).

## Steps

1. **Script.** Write `voiceover/<name>.<lang>.txt`: one spoken sentence per line, `#` for comments, optional start time `[0:04]` to match a moment on screen. Hebrew lines stay under 200 characters and use Hebrew letters only, so spell out numbers and Latin names. Done when the user has approved the wording.
2. **Pronunciations.** Put brand names and words the voice gets wrong in `voiceover/pronunciations.json`: `{"en": {"Archaser": "Ar-chaser"}, "he": {"Cloudial": "קְלָאוּדִיאַל"}}`. English subtitles keep the original spelling; Hebrew ones show the Hebrew spelling once step 3 has run. **English words in Hebrew audio sound English.** Every word that is English in the Hebrew text (Salesforce, Ask Me, Cloudial Insight) is said with English pronunciation, and only that word: the Hebrew around it stays Hebrew. A Latin name written in Hebrew letters comes out with a Hebrew accent, so record the word with the Hebrew engine's `language_id="en"` and splice it into the line (the Cloudial video kit's `voice/en-askme-he.py` does this for words anywhere in a line).
3. **Nikud (Hebrew only).** `vo nikud <script>` writes `<script>.nikud.txt` with vowel marks. The voice reads the marks, so before recording, go through that file **word by word** and decide for each word whether its marks give the sound a speaker would say, adding, fixing or removing them. This is the only step that catches them: `vo check` compares letters, not vowels. Look for:
   - **Dagesh in ב, כ, פ** (check every one): the dot decides the sound (b/v, k/kh, p/f). Mark it as a speaker says the word, even where formal nikud differs: the user wants כל to keep its K after a prefix (וכל, לכל, בכל, הכל), so לְכּוֹל ("lekol"), not "lekhol".
   - **Homographs**: ציון as a score is צִיּוּן (צִיּוֹן is Zion); ליד as a lead is לִיד (לְיַד is "next to"); שם as a name is שֵׁם (שָׁם is "there"); also סֵפֶר/סַפָּר, עָמוּס/עָמוֹס.
   - **ש**: shin or sin dot (חִיפּוּשִׂים, not חִיפּוּשִׁים).

   Done when every word has been checked. That file is the one to record.
4. **Record.** `vo say <script> --lang en|he` writes `narration.wav`, `narration.srt` and one file per line. Only changed lines are recorded again. Hebrew is slow (it runs on the CPU), so run it in the background. A new Hebrew line is recorded up to `--tries` times (4) and the take the transcriber understands best is kept. If `sounds-he.wav` is in `~/.local/share/voiceover`, the Hebrew voice keeps its own sound and copies that person's pronunciation (a throaty ח); `--sounds <wav>` picks another sample, `--sounds none` skips it.
5. **Trim and check (Hebrew only).** The voice sometimes adds a stray sound or a clear word ("what") after a line. `vo trim <output folder>` cuts each line after its last word, rebuilds the narration, and names lines that end on an unexpected word. Then `vo check <output folder>` transcribes each line and marks the ones not understood as WEAK. For each: fix the nikud, or `vo say ... --retake <line numbers>` for a new performance, then trim again. Lines get shorter, so time the video after this step. Done when no line is WEAK and the user has listened to the narration: the transcript misses stray sounds and wrong vowels.

   **For Ofir's videos, record every line with seed 6** and the `sounds-he.wav` sample, from the first recording on: it is the take Ofir chose by ear (option 5 of the Ask Me samples). In the Cloudial video kit that is `voice/say-he-mix.py` with `"seed": 6` (`voice/say-he-dash.sh` does it for a whole script). Don't let the transcriber score choose between seeds (`--tries`, `best-he-askme.py`): it can't hear ח. Change the seed only for a line whose words come out wrong or whose ח Ofir names as bad.

   **The throaty ח is checked by ear.** `vo check` compares words only and can't hear how ח sounds, and each take differs. Before building a Hebrew video, send the user every line that has a ח and ask them to name the bad ones. When they pick a good take, record the other ח lines with the same sample and seed, and ask them to listen again.

6. **Video.** `vo mux <video> <narration.wav> <output.mp4>` always writes a new file. `--keep-audio 0.15` keeps the original sound underneath; `--extend` holds the last frame when the narration is longer. Done when the user has the output path.

## Limits

- Hebrew audio carries Resemble AI's inaudible watermark, which marks it as AI-generated. Leave it in.
- The Hebrew voice imitates `models/reference-af_heart.wav`, a synthetic sample. Replace it, or add a `sounds-he.wav` pronunciation sample (about 20 seconds of natural speech), with a real person's recording only with that person's consent. The sample stays in the engine folder, never in a repo.
- Credit for published videos: nikud by Dicta (dictabert-large-char-menaked, CC-BY-4.0).
- To update packages, run `locks/relock.sh` (it only takes releases at least 14 days old), then `install.sh`. Model files are fixed by checksum in `install.sh`.
