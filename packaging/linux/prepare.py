"""Prepare a QA-only Linux candidate from the exact published Hydro release."""
import hashlib, io, json, os, pathlib, shutil, tarfile, urllib.request, zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=ROOT/'qualification'
OUT.mkdir(exist_ok=True)
DEB_SHA='399fc8e32bc05861ced11566d7dd0e53db8e9b576f326715612520423432fe60'
DEB_URL='https://github.com/wtzet-eng/groundsurf-hydro-web/releases/download/v0.1.92-ubuntu-evaluation/GroundSurf-Hydro-0.1.92-Ubuntu-amd64.deb'
SOLVER_URL='https://github.com/MODFLOW-ORG/modflow6/releases/download/6.8.2/mf6.8.2_linux.zip'
LINUX_PIN='16bd7ea66b1d8440af4168619f5bcc4518e69da4814ef4ceadb2b3407e1a0082'
pin={'archive_sha256':'69847a003a4259d69f0ae637bc191b99097650062847f39ed17d234fd8596f37','platform':'linux-x86_64','version':'6.8.2'}
def fetch(url, name, size, digest):
    p=OUT/name
    with urllib.request.urlopen(url,timeout=60) as r, p.open('wb') as f:
        total=0
        while block:=r.read(1024*1024):
            total+=len(block)
            if total>size:raise ValueError('Archive exceeds pinned size')
            f.write(block)
    assert p.stat().st_size==size and hashlib.sha256(p.read_bytes()).hexdigest()==digest, name
    return p
raw=fetch(DEB_URL,'hydro.deb',1297704,DEB_SHA).read_bytes()
assert raw[:8]==b'!<arch>\n'
i=8;data=None
while i<len(raw):
    h=raw[i:i+60];assert len(h)==60 and h[58:]==b'`\n'
    n=h[:16].decode().strip().rstrip('/');sz=int(h[48:58]);i+=60
    if n=='data.tar.xz':data=raw[i:i+sz]
    i+=sz+(sz%2)
assert data is not None
src=OUT/'app';src.mkdir()
with tarfile.open(fileobj=io.BytesIO(data),mode='r:xz') as t:
    for m in t:
        n=m.name.removeprefix('./');prefix='usr/lib/groundsurf-hydro/'
        if not n.startswith(prefix):continue
        rel=pathlib.PurePosixPath(n[len(prefix):]);assert '..' not in rel.parts and not rel.is_absolute() and '\\' not in str(rel)
        q=src.joinpath(*rel.parts)
        if m.isdir():q.mkdir(parents=True,exist_ok=True)
        else:
            assert m.isfile(),m.name
            q.parent.mkdir(parents=True,exist_ok=True)
            with t.extractfile(m) as a,q.open('wb') as b:shutil.copyfileobj(a,b)
solver=fetch(SOLVER_URL,'mf6.8.2_linux.zip',136891265,pin['archive_sha256'])
bin_dir=src/'bin';bin_dir.mkdir();exe=bin_dir/'mf6'
with zipfile.ZipFile(solver) as z:
    members=[n for n in z.namelist() if n.endswith('/bin/mf6')];assert len(members)==1
    info=z.getinfo(members[0]);assert 0<info.file_size<100_000_000
    with z.open(info) as a,exe.open('wb') as b:shutil.copyfileobj(a,b)
    pin.update(member=members[0],exe_size=info.file_size,exe_sha256=hashlib.sha256(exe.read_bytes()).hexdigest())
assert pin['exe_sha256']==LINUX_PIN
exe.chmod(0o755)
(OUT/'linux-solver-pin.json').write_text(json.dumps(pin,indent=2))
print("PASS exact public application and original Linux MODFLOW; no source modifications")
