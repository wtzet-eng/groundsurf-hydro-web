"""Launch bundled Hydro without system Python or internet installation."""
import os,sys
from pathlib import Path
root=Path(__file__).resolve().parent
app=root/'app'; data=Path(os.environ['LOCALAPPDATA'])/'GroundSurf'/'HydroData'
data.mkdir(parents=True,exist_ok=True)
os.environ['GROUNDSURF_HYDRO_ENGINE']=str(app/'bin'/'mf6.exe')
os.environ['GROUNDSURF_HYDRO_DATA']=str(data)
sys.path.insert(0,str(app));os.chdir(app)
from release.app import main
main()
