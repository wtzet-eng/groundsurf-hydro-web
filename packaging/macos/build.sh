#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
python -m PyInstaller --noconfirm --clean --onedir --windowed --name 'GroundSurf Hydro' --osx-bundle-identifier net.groundsurf.hydro --target-architecture x86_64 --paths qualification/app --add-data 'qualification/app/examples:examples' --collect-all flopy --collect-submodules h11 --collect-submodules h21 --collect-submodules h22 --collect-submodules release packaging/macos/launcher.py
app='dist/GroundSurf Hydro.app'
mkdir -p "$app/Contents/Resources/solver" "$app/Contents/Resources/notices"
cp qualification/app/bin/mf6 "$app/Contents/Resources/solver/mf6"
cp qualification/macos-solver-pin.json "$app/Contents/Resources/solver/solver-pin.json"
cp qualification/compiler.txt "$app/Contents/Resources/notices/compiler.txt"
cp qualification/linkage.txt "$app/Contents/Resources/notices/solver-linkage.txt"
cp modflow-source/LICENSE.md "$app/Contents/Resources/notices/MODFLOW-source-LICENSE.md"
cp packaging/windows/MODFLOW-LICENSE.txt "$app/Contents/Resources/notices/MODFLOW-LICENSE.txt"
chmod 755 "$app/Contents/Resources/solver/mf6"
cmp qualification/app/bin/mf6 "$app/Contents/Resources/solver/mf6"
# Internal ad-hoc app signature. Preserve the verified upstream solver binary.
codesign --force --sign - "$app"
codesign --verify --deep --strict --verbose=2 "$app"
mkdir -p macos-dist
archive="$PWD/macos-dist/GroundSurf-Hydro-0.1.92-macOS-x86_64-INTERNAL.zip"
ditto -c -k --sequesterRsrc --keepParent "$app" "$archive"
mkdir -p qualification/relocated
ditto -x -k "$archive" qualification/relocated
check="$PWD/qualification/relocated/GroundSurf Hydro.app"
codesign --verify --deep --strict --verbose=2 "$check"
cmp qualification/app/bin/mf6 "$check/Contents/Resources/solver/mf6"
"$check/Contents/MacOS/GroundSurf Hydro" --verify-bundle "$PWD/macos-dist/frozen-verification.json"
python -c 'import json; d=json.load(open("macos-dist/frozen-verification.json")); assert len(d["cases"])==6 and d["frozen"] and d["gui_startup"]; print(json.dumps(d,indent=2))'
(cd macos-dist; shasum -a 256 *.zip > SHA256SUMS.txt)
