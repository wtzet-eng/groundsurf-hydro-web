"""Verify installed Ubuntu Hydro and user-local publisher-pinned runtime."""
import hashlib,json,os,pathlib,subprocess,sys
root=pathlib.Path('/usr/lib/groundsurf-hydro');out=pathlib.Path.cwd()/'qualification';out.mkdir(exist_ok=True)
data=pathlib.Path(os.environ['XDG_DATA_HOME'])/'GroundSurf'/'Hydro';engine=data/'runtime-0192-cp312-amd64/bin/mf6';pin='16bd7ea66b1d8440af4168619f5bcc4518e69da4814ef4ceadb2b3407e1a0082'
assert hashlib.sha256(engine.read_bytes()).hexdigest()==pin
os.environ['GROUNDSURF_HYDRO_ENGINE']=str(engine);os.environ['GROUNDSURF_HYDRO_DATA']=str(data)
sys.path.insert(0,str(root));import hydro,numpy as np, tkinter as tk
from release.app import Hydro
records=[]
for i in range(6):
 label=f'{i:02}';ref=root/'examples/verified-runs'/label;w=out/'runs'/label
 s=hydro.run(json.loads((ref/'model.json').read_text()),w);assert s['state']=='success' and s['solver_sha256']==pin
 with np.load(ref/'results.npz',allow_pickle=False) as a,np.load(w/'results.npz',allow_pickle=False) as b:
  np.testing.assert_allclose(b['times'],a['times'],rtol=0,atol=1e-9);np.testing.assert_allclose(b['head'],a['head'],rtol=0,atol=1e-5);np.testing.assert_allclose(b['discharge'],a['discharge'],rtol=1e-6,atol=1e-7)
  records.append({'case':label,'head_max_abs_error_m':float(np.max(np.abs(b['head']-a['head']))),'discharge_max_abs_error_m_per_day':float(np.max(np.abs(b['discharge']-a['discharge']))),'budget_max_percent':s['max_budget_discrepancy_percent']})
 print('PASS',records[-1],flush=True)
window=tk.Tk();gui=Hydro(window);window.update_idletasks();window.update();assert len(gui.tabs.tabs())==4;window.destroy()
(out/'installed-verification.json').write_text(json.dumps({'cases':records,'gui_startup':True,'solver_sha256':pin},indent=2));print('PASS installed Ubuntu scientific comparisons and GUI')
