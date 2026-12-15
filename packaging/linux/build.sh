#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
py=${GS_BUILD_PYTHON:?}
"$py" -m PyInstaller --noconfirm --clean --onedir --name GroundSurf-Hydro --paths qualification/app --add-data 'qualification/app/examples:examples' --hidden-import PIL._tkinter_finder --hidden-import PIL._imagingtk --collect-all flopy --collect-submodules h11 --collect-submodules h21 --collect-submodules h22 --collect-submodules release packaging/linux/launcher.py
mkdir -p qualification/portable/runtime
# PyInstaller may produce internal relative symlinks. Materialize only verified in-tree regular file targets so the unprivileged installer never follows external links.
"$py" - <<'PY'
from pathlib import Path
import shutil
p=Path('dist/GroundSurf-Hydro').resolve()
for x in p.rglob('*'):
 if x.is_symlink():
  q=x.resolve(strict=True);assert q.is_relative_to(p) and q.is_file(),x
  x.unlink();shutil.copy2(q,x)
shutil.copytree(p,Path('qualification/portable/runtime'),dirs_exist_ok=True)
PY
p=qualification/portable/runtime
mkdir -p "$p/solver"
cp qualification/app/bin/mf6 "$p/solver/mf6"; chmod 755 "$p/solver/mf6"
cmp qualification/app/bin/mf6 "$p/solver/mf6"
xvfb-run -a "$p/GroundSurf-Hydro" --verify-bundle "$PWD/qualification/frozen-verification.json"
