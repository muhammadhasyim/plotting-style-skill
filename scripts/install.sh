#!/usr/bin/env bash
# Installer & dependency verifier for the `plotting-style-skill` agent skill.
#
# Usage:
#   bash scripts/install.sh --check-deps
#   bash scripts/install.sh --global              # symlink into Antigravity, Claude Code, Codex, & Gemini CLI
#   bash scripts/install.sh --global --copy       # copy files instead of symlinking
#   bash scripts/install.sh --target /path/to/dir # install into <dir>/plotting-style-skill
#   bash scripts/install.sh --install-fonts       # install bundled CMU Serif .otf fonts into user font dir

set -euo pipefail

SKILL_NAME="plotting-style-skill"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ -d "${ROOT_DIR}/skills/${SKILL_NAME}" && -f "${ROOT_DIR}/skills/${SKILL_NAME}/SKILL.md" ]]; then
  SKILL_DIR="${ROOT_DIR}/skills/${SKILL_NAME}"
else
  SKILL_DIR="${ROOT_DIR}"
fi

MODE="global"
COPY_MODE=0
TARGET_DIR=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check-deps)
      MODE="check"
      shift
      ;;
    --install-fonts)
      MODE="fonts"
      shift
      ;;
    --global)
      MODE="global"
      shift
      ;;
    --copy)
      COPY_MODE=1
      shift
      ;;
    --target)
      MODE="target"
      TARGET_DIR="$2"
      shift 2
      ;;
    -h|--help)
      sed -n '2,10p' "$0"
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

resolve_python() {
  if [[ -n "${PYTHON:-}" ]]; then
    echo "${PYTHON}"
  elif [[ -x "${PWD}/.pixi/envs/default/bin/python" ]]; then
    echo "${PWD}/.pixi/envs/default/bin/python"
  elif [[ -x "${PWD}/.venv/bin/python" ]]; then
    echo "${PWD}/.venv/bin/python"
  else
    echo "python3"
  fi
}

install_fonts() {
  local src_fonts="${SKILL_DIR}/fonts"
  if [[ ! -d "$src_fonts" ]]; then
    echo "Bundled fonts directory not found at: $src_fonts" >&2
    exit 1
  fi
  local dest_fonts
  if [[ "$(uname -s)" == "Darwin" ]]; then
    dest_fonts="${HOME}/Library/Fonts/cmu"
  else
    dest_fonts="${HOME}/.local/share/fonts/cmu"
  fi
  mkdir -p "$dest_fonts"
  cp -f "${src_fonts}"/cmun*.otf "$dest_fonts"/
  if [[ -f "${src_fonts}/OFL.txt" ]]; then
    cp -f "${src_fonts}/OFL.txt" "$dest_fonts"/
  fi
  if command -v fc-cache >/dev/null 2>&1; then
    fc-cache -f "$dest_fonts" >/dev/null 2>&1 || true
  fi
  echo "Installed CMU Serif OpenType fonts to: $dest_fonts"
}

check_deps() {
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
  local py
  py="$(resolve_python)"
  echo "Checking Python dependencies with: $py"
  SKILL_DIR_ENV="$SKILL_DIR" "$py" - <<'PY'
import importlib, os, sys
from pathlib import Path
sys.modules.setdefault("pymupdf.layout", None)
sys.modules.setdefault("pymupdf_layout", None)

pkgs = [
    ("matplotlib", "Core 2D layout & vector PDF plotting (REQUIRED)"),
    ("numpy", "Array & camera math (REQUIRED)"),
    ("scipy", "KDE, splines, & spatial trees (REQUIRED)"),
    ("PIL", "Pillow multi-layer RGBA compositing (REQUIRED)"),
    ("pymupdf", "PDF font fixing, print-size audit, & PNG preview (REQUIRED)"),
    ("fontTools", "CFF -> TrueType CMU Serif outline conversion (REQUIRED)"),
    ("pymol", "Headless 3D biomolecular structure ray-tracing (3D panels)"),
    ("gemmi", "Fast mmCIF/PDB structure parsing (3D panels)"),
    ("rdkit", "Small-molecule stereochemistry & topology (ligand panels)"),
    ("mdtraj", "DSSP secondary structure & H-bond dipole energies (optional)"),
]
for mod, desc in pkgs:
    try:
        importlib.import_module(mod)
        status = "OK"
    except Exception:
        status = "MISSING"
    print(f"  [{status:7s}] {mod:12s} - {desc}")

skill_dir = Path(os.environ["SKILL_DIR_ENV"])
font_dirs = [
    skill_dir / "fonts",
    Path.home() / ".local/share/fonts/cmu",
    Path.home() / "Library/Fonts/cmu",
    Path.home() / "Library/Fonts",
    Path("/usr/share/fonts/opentype/cmu"),
]
found_dir = next((d for d in font_dirs if d.is_dir() and list(d.glob("cmun*.otf"))), None)
if found_dir is not None:
    n_otf = len(list(found_dir.glob("cmun*.otf")))
    print(f"  [{'OK':7s}] CMU Serif    - {n_otf} .otf file(s) in {found_dir}")
else:
    print(f"  [{'MISSING':7s}] CMU Serif    - no cmun*.otf found (falls back to DejaVu Serif)")

import shutil
tex_bins = [b for b in ("tectonic", "lualatex", "pdflatex") if shutil.which(b)]
print(f"  [{'OK' if tex_bins else 'MISSING':7s}] LaTeX/TikZ   - {', '.join(tex_bins) if tex_bins else 'no tectonic/lualatex/pdflatex on PATH (TikZ mode)'}")
PY
}

install_one() {
  local dest_parent="$1"
  local dest="${dest_parent}/${SKILL_NAME}"
  mkdir -p "$dest_parent"
  if [[ "$dest" == "$SKILL_DIR" ]]; then
    echo "  [SKIP] $dest is already the source skill directory"
    return
  fi
  rm -rf "$dest"
  if [[ "$COPY_MODE" -eq 1 ]]; then
    cp -R "$SKILL_DIR" "$dest"
    rm -rf "${dest}/scripts/__pycache__"
    echo "  [COPIED]   $dest"
  else
    ln -s "$SKILL_DIR" "$dest"
    echo "  [SYMLINK]  $dest -> $SKILL_DIR"
  fi
}

if [[ "$MODE" == "check" ]]; then
  check_deps
  exit 0
elif [[ "$MODE" == "fonts" ]]; then
  install_fonts
  exit 0
elif [[ "$MODE" == "target" ]]; then
  install_one "$TARGET_DIR"
  exit 0
elif [[ "$MODE" == "global" ]]; then
  echo "Installing ${SKILL_NAME} across global agent skill directories:"
  install_one "${HOME}/.gemini/config/skills"   # Antigravity 2.0 global skills
  install_one "${HOME}/.claude/skills"          # Claude Code global skills
  install_one "${HOME}/.agents/skills"          # Codex / standard Agent Skills
  install_one "${HOME}/.codex/skills"           # Codex CLI skills
  install_one "${HOME}/.gemini/skills"          # Gemini CLI global skills
  echo "Done."
fi
