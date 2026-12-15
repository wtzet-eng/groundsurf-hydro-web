"""Per-user, package-manager-independent installation. No privileged operations."""
import hashlib,json,os,pathlib,shutil,sys,tempfile
P=pathlib.Path; here=P(__file__).resolve().parent
meta=json.loads((here/'package.json').read_text()); name=meta['id']; title=meta['title']; data=P(os.environ.get('XDG_DATA_HOME',str(P.home()/'.local/share')))
assert os.getuid()!=0 and data.is_absolute()
assert not any(c in str(data) for c in '\\"$`%\n\r\t'), 'Unsupported desktop-entry path'
app=data/name; desktop=data/'applications'/(name+'.desktop')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def manifest(root):
 out={}
 for p in root.rglob('*'):
  assert not p.is_symlink(),p
  if p.is_file():out[p.relative_to(root).as_posix()]=digest(p)
 return out
if sys.argv[1:]==['--uninstall']:
 assert here==app.resolve() and (app/'.installed-manifest.json').is_file(), 'Use installed uninstaller'
 files=json.loads((app/'.installed-manifest.json').read_text())
 for rel,h in files.items():
  p=app/rel
  assert p.resolve().is_relative_to(app.resolve()) and not p.is_symlink()
  if p.is_file() and digest(p)==h:p.unlink()
  elif p.exists():print('Preserved modified file:',p)
 for p in sorted((p for p in app.rglob('*') if p.is_dir() and not p.is_symlink()),key=lambda x:len(x.parts),reverse=True):
  try:p.rmdir()
  except OSError:pass
 if desktop.is_file() and not desktop.is_symlink() and f'X-GroundSurf-Package={name}\n' in desktop.read_text():desktop.unlink()
 (app/'.installed-manifest.json').unlink()
 try:app.rmdir()
 except OSError:print('Preserved additional files:',app)
 print('Removed installed package. User modelling data was not touched.');sys.exit(0)
assert not sys.argv[1:], 'Unknown argument'
assert not app.exists() and not app.is_symlink() and not desktop.exists() and not desktop.is_symlink(), 'Existing installation or unrelated path; uninstall the old edition first'
files=manifest(here);assert files
for p in (data,data/'applications'):
 p.mkdir(parents=True,exist_ok=True);assert not p.is_symlink()
with tempfile.TemporaryDirectory(prefix='.groundsurf-stage-',dir=data) as temp:
 stage=P(temp)/name;shutil.copytree(here,stage);assert manifest(stage)==files
 (stage/'.installed-manifest.json').write_text(json.dumps(files,indent=2));stage.rename(app)
try:
 with desktop.open('x') as f:f.write(f'[Desktop Entry]\nType=Application\nName={title}\nExec="{app}/launch.sh"\nTerminal=false\nCategories=Science;Geoscience;\nX-GroundSurf-Package={name}\n')
except BaseException:
 print('Package copied, desktop entry not created. Use installed launch.sh or uninstall.sh.');raise
print('Installed:',app,'\nLaunch:',app/'launch.sh','\nUninstall:',app/'uninstall.sh')
