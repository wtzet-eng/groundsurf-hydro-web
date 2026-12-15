"""Stage publisher-pinned native scientific runtime for offline installer QA."""
import json,shutil,subprocess,sys,sysconfig
from pathlib import Path
assert sys.platform=='win32' and sys.version_info[:3]==(3,12,10)
root=Path(__file__).resolve().parents[2]; dest=root/'payload'; dest.mkdir()
base=Path(sys.base_prefix); py=dest/'python';py.mkdir()
for name in ['DLLs','tcl','Lib']:
    shutil.copytree(base/name,py/name,ignore=shutil.ignore_patterns('site-packages','__pycache__','*.pyc'))
for pat in ['python*.exe','python*.dll','vcruntime*.dll','LICENSE.txt']:
    for p in base.glob(pat):shutil.copy2(p,py/p.name)
assert (py/'LICENSE.txt').is_file() and (py/'pythonw.exe').is_file() and (py/'python312.dll').is_file()
subprocess.run([sys.executable,'-m','pip','--isolated','install','--only-binary=:all:','--require-hashes','--target',str(py/'Lib'/'site-packages'),'-r',str(root/'packaging/qa/requirements-windows-hashed.txt')],check=True)
shutil.copytree(root/'qualification/app',dest/'app',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
for f in ['launcher.py','MODFLOW-LICENSE.txt']:shutil.copy2(root/'packaging/windows'/f,dest/f)
(dest/'README.txt').write_text('GroundSurf Hydro 0.1.92 Windows x64 offline evaluation. Bundled CPython 3.12.10, pinned scientific wheels and native MODFLOW 6.8.2. Use the Start menu shortcut. Synthetic examples only; local Schoonhoven research archive is not included. Research software, not qualified engineering design. Unsigned evaluation; do not bypass OS security protections. User modelling data is stored separately under LOCALAPPDATA/GroundSurf/HydroData.\n',encoding='utf-8')
(dest/'GroundSurf-Hydro.marker').write_text('GroundSurf Hydro 0.1.92 Windows x64\n')
print('Staged bundled runtime',py)
