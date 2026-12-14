"""Export with LibreOffice and render review images (local fallback supported)."""
from pathlib import Path
import subprocess,os,fitz,shutil
from PIL import Image,ImageDraw
r=Path(__file__).resolve().parent
soffice=shutil.which('libreoffice') or shutil.which('soffice')
env=os.environ.copy()
if not soffice:
 root=Path('/workspace/work/presentation/lo-root');prog=root/'usr/lib/libreoffice/program';soffice=str(prog/'soffice')
 env['LD_LIBRARY_PATH']=str(prog)+':'+str(root/'usr/lib/x86_64-linux-gnu')
env['SAL_USE_VCLPLUGIN']='svp'
ppt=r/'Spatial_Statistics_Professor_Revision.pptx'
res=subprocess.run([soffice,'--headless','-env:UserInstallation=file:///tmp/spatial-presentation-lo-profile','--convert-to','pdf','--outdir',str(r),str(ppt)],env=env,capture_output=True,text=True,timeout=120)
print(res.stdout,res.stderr);assert res.returncode==0
pdf=r/f'{ppt.stem}.pdf';p=fitz.open(pdf);assert len(p)==15
for i in range(15):p[i].get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(r/f'render/slide_{i+1:02d}.png')
for start,end in [(0,6),(6,12),(12,15)]:
 sheet=Image.new('RGB',(1280,380*((end-start+1)//2)), '#ddd')
 for n,i in enumerate(range(start,end)):
  im=Image.open(r/f'render/slide_{i+1:02d}.png');im.thumbnail((640,360))
  x=(n%2)*640;y=(n//2)*380;sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+10,y+362),f'Slide {i+1}',fill='black')
 sheet.save(r/f'render/contact_{start+1}.png')
print('Verified rendered PDF: 15 pages.')
