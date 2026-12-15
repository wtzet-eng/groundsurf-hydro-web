"""Native Apple Silicon scientific regression; no private data, no installer claim."""
import hashlib, json, os, pathlib, subprocess, sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=ROOT/'qualification';OUT.mkdir(exist_ok=True);SRC=pathlib.Path(os.environ.get('GS_HYDRO_APP',str(OUT/'app'))).resolve()
import platform
assert sys.platform=='darwin' and platform.machine()=='arm64' and sys.version_info[:2]==(3,12)
os.environ['GROUNDSURF_HYDRO_ENGINE']=str(SRC/'bin/mf6');os.environ['GROUNDSURF_HYDRO_DATA']=str(OUT/'data')
sys.path.insert(0,str(SRC));os.chdir(SRC)
import numpy as np
if os.environ.get('GS_BUNDLED_PYTHON'):
    expected=pathlib.Path(os.environ['GS_BUNDLED_PYTHON']).resolve()
    assert pathlib.Path(sys.executable).resolve().is_relative_to(expected)
    assert pathlib.Path(np.__file__).resolve().is_relative_to(expected)
import hydro
import tkinter as tk
from release.app import Hydro
pin=json.loads((OUT/'macos-solver-pin.json').read_text())
assert hydro.ENGINE_SHA==pin['exe_sha256']
assert hashlib.sha256(hydro.ENGINE.read_bytes()).hexdigest()==hydro.ENGINE_SHA
version=subprocess.run([str(hydro.ENGINE),'-v'],capture_output=True,text=True,check=True,timeout=20).stdout.strip()
assert '6.8.2' in version,version
records=[]
for i in range(6):
    label=f'{i:02}';ref=SRC/'examples/verified-runs'/label;w=OUT/'macos-runs'/label
    status=hydro.run(json.loads((ref/'model.json').read_text()),w)
    assert status['state']=='success' and status['solver_sha256']==pin['exe_sha256']
    with np.load(ref/'results.npz',allow_pickle=False) as a,np.load(w/'results.npz',allow_pickle=False) as b:
        np.testing.assert_allclose(b['times'],a['times'],rtol=0,atol=1e-9)
        np.testing.assert_allclose(b['head'],a['head'],rtol=0,atol=1e-5)
        np.testing.assert_allclose(b['discharge'],a['discharge'],rtol=1e-6,atol=1e-7)
        rec={'case':label,'head_max_abs_error_m':float(np.max(np.abs(b['head']-a['head']))),'discharge_max_abs_error_m_per_day':float(np.max(np.abs(b['discharge']-a['discharge']))),'budget_max_percent':status['max_budget_discrepancy_percent']}
    records.append(rec);print('PASS',rec,flush=True)
root=tk.Tk();gui=Hydro(root);root.update_idletasks();root.update();assert root.winfo_exists() and len(gui.tabs.tabs())==4;root.destroy()
report={'solver':version,'solver_sha256':pin['exe_sha256'],'cases':records,'gui_startup':True,'installer_qualified':False,'head_abs_tolerance_m':1e-5,'discharge_abs_tolerance_m_per_day':1e-7,'discharge_relative_tolerance':1e-6}
(OUT/'macos-verification.json').write_text(json.dumps(report,indent=2));print('PASS native Apple Silicon numerical comparison and GUI startup')
