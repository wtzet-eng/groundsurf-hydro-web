"""Frozen native Hydro app. No external Python or runtime setup required."""
import os,sys,pathlib,json,hashlib,subprocess
P=pathlib.Path
root=P(sys._MEIPASS) if getattr(sys,'frozen',False) else P(__file__).resolve().parents[2]/'qualification/app'
assert getattr(sys,'frozen',False), 'Use the packaged application'
solver=P(sys.executable).resolve().parents[1]/'Resources/solver/mf6'
pin=json.loads((solver.parent/'solver-pin.json').read_text(encoding='utf-8'))
assert pin['platform']=='macos-x86_64' and pin['source_commit']=='cea8ddbc4028b38ab572318602bb1dc4ce36408b'
assert hashlib.sha256(solver.read_bytes()).hexdigest()==pin['exe_sha256']
data=P.home()/'Library/Application Support/GroundSurf/HydroData'
qa=len(sys.argv)==3 and sys.argv[1]=='--verify-bundle'
if qa:data=P(sys.argv[2]).resolve().parent/'qa-data'
data.mkdir(parents=True,exist_ok=True)
os.environ['GROUNDSURF_HYDRO_ENGINE']=str(solver);os.environ['GROUNDSURF_HYDRO_DATA']=str(data)
import numpy as np
import hydro
import tkinter as tk
from release.app import Hydro,main
if qa:
 report=P(sys.argv[2]).resolve();cases=[]
 assert hydro.ENGINE==solver
 for i in range(6):
  label=f'{i:02}';ref=root/'examples/verified-runs'/label;w=data/'runs'/label
  status=hydro.run(json.loads((ref/'model.json').read_text(encoding='utf-8')),w);assert status['state']=='success' and status['solver_sha256']==hydro.ENGINE_SHA
  with np.load(ref/'results.npz',allow_pickle=False) as a,np.load(w/'results.npz',allow_pickle=False) as b:
   np.testing.assert_allclose(b['times'],a['times'],rtol=0,atol=1e-9);np.testing.assert_allclose(b['head'],a['head'],rtol=0,atol=1e-5);np.testing.assert_allclose(b['discharge'],a['discharge'],rtol=1e-6,atol=1e-7)
   cases.append({'case':label,'head_max_abs_error_m':float(np.max(np.abs(b['head']-a['head']))),'discharge_max_abs_error_m_per_day':float(np.max(np.abs(b['discharge']-a['discharge'])))})
 window=tk.Tk();gui=Hydro(window);window.update_idletasks();window.update();assert len(gui.tabs.tabs())==4;window.destroy()
 report.write_text(json.dumps({'cases':cases,'frozen':True,'gui_startup':True,'solver_sha256':hydro.ENGINE_SHA},indent=2))
else:main()
