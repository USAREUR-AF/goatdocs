#!/usr/bin/env bash
# Install the explainer toolchain user-locally, pinned. Nothing goes system-wide; no account,
# no key, no metered service. Re-running is safe: each step is skipped when already in place.
#
#   ~/.local/share/goat-explainer/env     Python 3.12, Manim CE, ffmpeg (conda-forge), Kokoro
#   ~/.local/share/goat-explainer/models  Kokoro-82M ONNX weights and voices (sha256-checked)
#   ~/.local/share/fonts/goat-explainer   Geist and Geist Mono (OFL-1.1, sha256-checked)
#
# Manim's Cairo and Pango bindings have no Linux wheels on PyPI, so the env comes from
# conda-forge through micromamba, which ships them prebuilt. macOS works the same way
# (micromamba osx-arm64).
set -euo pipefail

HOME_DIR="${GOAT_EXPLAINER_HOME:-$HOME/.local/share/goat-explainer}"
FONT_DIR="$HOME/.local/share/fonts/goat-explainer"
export MAMBA_ROOT_PREFIX="$HOME_DIR/mamba"
mkdir -p "$HOME_DIR/bin" "$HOME_DIR/models" "$FONT_DIR"

case "$(uname -s)-$(uname -m)" in
  Linux-x86_64) MM_PLAT=linux-64 ;;
  Linux-aarch64) MM_PLAT=linux-aarch64 ;;
  Darwin-arm64) MM_PLAT=osx-arm64 ;;
  Darwin-x86_64) MM_PLAT=osx-64 ;;
  *) echo "setup: unsupported platform $(uname -sm)" >&2; exit 1 ;;
esac

sha256() { if command -v sha256sum >/dev/null; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
fetch() { # url sha256 dest
  if [[ -f "$3" ]] && echo "$2  $3" | sha256 -c --status 2>/dev/null; then return; fi
  curl -fsSL "$1" -o "$3.part"
  echo "$2  $3.part" | sha256 -c --status || { echo "setup: sha256 mismatch for $1" >&2; rm -f "$3.part"; exit 1; }
  mv "$3.part" "$3"
}

if [[ ! -x "$HOME_DIR/bin/micromamba" ]]; then
  curl -fsSL "https://micro.mamba.pm/api/micromamba/$MM_PLAT/2.10.0" | tar -xj -C "$HOME_DIR" bin/micromamba
fi

if [[ ! -x "$HOME_DIR/env/bin/manim" ]]; then
  "$HOME_DIR/bin/micromamba" create -y -q -p "$HOME_DIR/env" -c conda-forge --override-channels \
    python=3.12 manim=0.22.1 ffmpeg=9.1 pyyaml=6.0.3
fi
"$HOME_DIR/env/bin/pip" install -q kokoro-onnx==0.6.1 soundfile==0.14.0

K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1
fetch "$K/kokoro-v1.0.onnx" beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a "$HOME_DIR/models/kokoro-v1.0.onnx"
fetch "$K/voices-v1.0.bin"  bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d "$HOME_DIR/models/voices-v1.0.bin"

if [[ ! -f "$FONT_DIR/Geist-Regular.ttf" ]]; then
  Z="$HOME_DIR/geist-font-v1.9.2.zip"
  fetch https://github.com/vercel/geist-font/releases/download/v1.9.2/geist-font-v1.9.2.zip \
    15f066d58dcb99fb10014a49913009fdaf41e464cfb8851a44b44e593c95d3d8 "$Z"
  unzip -q -j -o "$Z" 'geist-font/Geist/ttf/*.ttf' 'geist-font/GeistMono/ttf/*.ttf' 'geist-font/OFL.txt' -d "$FONT_DIR"
  rm -f "$Z"
  fc-cache -f "$FONT_DIR" >/dev/null 2>&1 || true
fi

"$HOME_DIR/env/bin/python" -I -c "import manim, kokoro_onnx, yaml; print('setup: manim', manim.__version__)"
"$HOME_DIR/env/bin/ffmpeg" -hide_banner -buildconf | grep -c enable-libass >/dev/null || { echo "setup: ffmpeg lacks libass" >&2; exit 1; }
[[ "$(fc-list : family 2>/dev/null | grep -c "Geist Mono")" -gt 0 ]] || echo "setup: fontconfig does not list Geist Mono yet; run fc-cache -f" >&2
echo "setup: ready. Run: $HOME_DIR/env/bin/python -I $(dirname "$0")/explainer.py --help"
