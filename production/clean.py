import os
import sys
import tempfile
from pathlib import Path
import OpenEXR,numpy as np,subprocess
from PIL import Image,ImageFilter
source=Path(sys.argv[1])
output=Path(sys.argv[2])
output.parent.mkdir(parents=True,exist_ok=True)
f=OpenEXR.File(str(source),separate_channels=True)
a=f.channels()
keys=list(a.keys())
print(keys,flush=True)
def read(ch):
 chs=[k for k in keys if ch in k][:3]
 c=[k.rsplit('.',1)[0] for k in chs][0]
 return np.stack([a[c+'.'+j].pixels for j in ('RGB' if c+'.R' in a else 'XYZ')],axis=-1).astype('float32')
def write(fname,v):
 h,w,_=v.shape
 with open(fname,'wb') as out:
  out.write(f'PF\n{w} {h}\n-1.0\n'.encode('ascii'))
  v[::-1].tofile(out)
def restore(fname):
 with open(fname,'rb') as fp:
  fp.readline();w,h=map(int,fp.readline().split());fp.readline()
  return np.fromfile(fp,'f').reshape(h,w,3)[::-1]
with tempfile.TemporaryDirectory() as temp:
 path=str(Path(temp)/'frame')
 cmd=[os.environ.get('OIDN_DENOISE','oidnDenoise')]
 for flag,ch in [('--hdr','Combined'),('--alb','Denoising Albedo'),('--nrm','Denoising Normal')]:
  if not any(ch in k for k in keys):continue
  file=path+flag+'.pfm'
  write(file,read(ch))
  cmd.extend([flag,file])
 subprocess.run(cmd+['-o',path+'.pfm'],check=True)
 im=restore(path+'.pfm')
exec(Path(__file__).with_name('tone.py').read_text())
