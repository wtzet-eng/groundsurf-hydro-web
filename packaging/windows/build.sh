#!/bin/bash
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
cd "$root"
mkdir -p dist
python3 - <<'PY'
from pathlib import Path
r=Path('payload');assert (r/'python/pythonw.exe').is_file() and (r/'app/bin/mf6.exe').is_file()
with open('uninstall.nsh','w') as f:
 for p in sorted(x for x in r.rglob('*') if x.is_file()):f.write('Delete "$INSTDIR\\'+str(p.relative_to(r)).replace('/','\\')+'"\n')
 for p in sorted((x for x in r.rglob('*') if x.is_dir()),key=lambda x:len(x.parts),reverse=True):f.write('RMDir "$INSTDIR\\'+str(p.relative_to(r)).replace('/','\\')+'"\n')
PY
makensis -NOCONFIG "-DOUTPUT=$root/dist/GroundSurf-Hydro-0.1.92-Windows-x64-SETUP-UNSIGNED-TEST.exe" "-DSTAGE=$root/payload" "-DUNINSTALL_LIST=$root/uninstall.nsh" packaging/windows/setup.nsi
(cd dist; sha256sum *.exe > SHA256SUMS.txt)
