#!/usr/bin/env bash
# Install the local voice-over engine into one folder. Safe to re-run: finished steps are skipped.
#   bash install.sh            English + Hebrew (about 8 GB on disk)
#   bash install.sh --english  English only (about 1 GB)
# Uninstall: delete the engine folder (~/.local/share/voiceover, or $VOICEOVER_HOME).
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
VOICEOVER_HOME="${VOICEOVER_HOME:-$HOME/.local/share/voiceover}"
models="$VOICEOVER_HOME/models"
hebrew=1
case "${1:-}" in "") ;; --english) hebrew=0 ;; *) echo "usage: install.sh [--english]" >&2; exit 2 ;; esac
die() { echo "install: $*" >&2; exit 1; }

# --- this computer ---
if [[ "$(uname -s)" == Darwin ]]; then
  [[ "$(uname -m)" == arm64 ]] || die "needs an Apple Silicon Mac"
  [[ "$(sw_vers -productVersion | cut -d. -f1)" -ge 14 ]] || die "needs macOS 14 or newer (you have $(sw_vers -productVersion))"
  xcode-select -p >/dev/null 2>&1 || command -v brew >/dev/null || die "python3 is missing; run: xcode-select --install"
fi
command -v python3 >/dev/null || die "python3 is missing"
mkdir -p "$models"
need=$([[ $hebrew == 1 ]] && echo 14 || echo 3)
free=$(( $(df -Pk "$VOICEOVER_HOME" | awk 'NR==2 {print $4}') / 1048576 ))
[[ $free -ge $need ]] || die "needs $need GB free during install (you have $free GB)"

# --- uv (the package installer), private to this folder, pinned by checksum ---
export UV_CACHE_DIR="$VOICEOVER_HOME/uv-cache" UV_PYTHON_INSTALL_DIR="$VOICEOVER_HOME/python"
export UV_NO_CONFIG=1 UV_PYTHON_PREFERENCE=only-managed UV_LINK_MODE=copy
uv="$VOICEOVER_HOME/uv/bin/uv"
if ! "$uv" --version 2>/dev/null | grep -q " 0\.13\.12"; then
  echo "== uv"
  python3 -m venv --clear "$VOICEOVER_HOME/uv"
  cat > "$VOICEOVER_HOME/uv/req.txt" <<'R'
uv==0.13.12 \
  --hash=sha256:b936899bf70be332514f79d405d9c5ffaf9b3a76b9a300b6d377e3b5bc6ecb83 \
  --hash=sha256:b474962e22ab0a1ee00921698763df427e944c166e27b0699c7f87db4dc80f7a
R
  "$VOICEOVER_HOME/uv/bin/python" -m pip install -q --disable-pip-version-check --only-binary :all: --require-hashes -r "$VOICEOVER_HOME/uv/req.txt"
fi

# --- Python environments: exact versions, every file checked against its recorded hash ---
env_install() { # name python-version
  echo "== Python packages: $1"
  "$uv" python install -q "$2"
  [[ -x "$VOICEOVER_HOME/$1/bin/python" ]] || "$uv" venv -q -p "$2" "$VOICEOVER_HOME/$1"
  "$uv" pip sync -q -p "$VOICEOVER_HOME/$1/bin/python" --require-hashes --only-binary :all: "$here/locks/$1.txt"
}

# --- model files ---
sha() { python3 - "$1" <<'P'
import hashlib, sys
h = hashlib.sha256()
with open(sys.argv[1], "rb") as f:
    for block in iter(lambda: f.read(1 << 20), b""): h.update(block)
print(h.hexdigest())
P
}
fetch() { # path-under-models url [sha256]
  local dst="$models/$1"
  [[ -f "$dst" ]] && return
  echo "== $1"
  mkdir -p "$(dirname "$dst")"
  curl -fL --proto '=https' --proto-redir '=https' --retry 5 -C - --progress-bar -o "$dst.part" "$2" || die "download failed: $2 (re-run to resume)"
  if [[ -n "${3:-}" && "$(sha "$dst.part")" != "$3" ]]; then
    rm -f "$dst.part"; die "checksum mismatch for $1: file deleted, nothing was run"
  fi
  mv "$dst.part" "$dst"
}
gh=https://github.com/thewh1teagle
hf=https://huggingface.co

env_install en 3.14.6
fetch kokoro/kokoro-v1.0.onnx "$gh/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx" 7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5
fetch kokoro/voices-v1.0.bin  "$gh/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"  bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d

if [[ $hebrew == 1 ]]; then
  env_install he 3.11.15
  # Fixed revisions. Weights are safetensors only: the repo's .pt files can run code when opened.
  # The small .json files are plain data with no published checksum.
  cb="$hf/ResembleAI/chatterbox/resolve/5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18"
  fetch chatterbox/ve.safetensors           "$cb/ve.safetensors"           f0921cab452fa278bc25cd23ffd59d36f816d7dc5181dd1bef9751a7fb61f63c
  fetch chatterbox/s3gen.safetensors        "$cb/s3gen.safetensors"        2b78103c654207393955e4900aac14a12de8ef25f4b09424f1ef91941f161d4e
  fetch chatterbox/t3_mtl23ls_v2.safetensors "$cb/t3_mtl23ls_v2.safetensors" b1237586127ce98e7800a68e49938eb5092846862aabcb6e17b2fda7889a6c75
  fetch chatterbox/grapheme_mtl_merged_expanded_v1.json "$cb/grapheme_mtl_merged_expanded_v1.json"
  fetch dicta/dicta-1.0.int8.onnx "$gh/dicta-onnx/releases/download/model-files-v1.0/dicta-1.0.int8.onnx" 7cce394d6fce84d41fa37cc791e734aff3cb79ee44f2dec616d6cb1c6aa8a74d
  fetch dicta/tokenizer.json "$hf/dicta-il/dictabert-large-char-menaked/resolve/d311fbf7c403e50b040440e4859ac78064d025d0/tokenizer.json"
  wh="$hf/ivrit-ai/whisper-large-v3-turbo-ct2/resolve/72ad623a37947395efcc3933132353790e5a12f5"
  fetch whisper-he/model.bin "$wh/model.bin" db2a2265aa012c16c7db9edda3d699c99f984efdd3f2e22a72a8ce7e9720f3a2
  for f in config.json preprocessor_config.json tokenizer.json vocabulary.json; do fetch "whisper-he/$f" "$wh/$f"; done
fi

rm -rf "$UV_CACHE_DIR"
echo "== self-test"
bash "$here/scripts/vo" selftest
