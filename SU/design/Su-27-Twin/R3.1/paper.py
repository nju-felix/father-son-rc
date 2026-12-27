from pathlib import Path
import fitz,math
from fontTools import subset
from fontTools.ttLib import TTFont
from design import ROOT
D=ROOT.parents[2]/'build/r31'
D.mkdir(exist_ok=True,parents=True)
pt=72/25.4
ink='132F42';gray='38576C';teal='00695E';red='A9331C';blue='205F9E';lite='F1F6F8';orange='F9B343';line='B7C9D2';pink='FDEDE6';mint='DEF2EE';wh='FFFFFF'
chars=''.join((ROOT/src).read_text() for src in ['design.py','guide.py','templates.py'])+'0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
fonts=[]
for k in ('Regular','Bold'):
 path=D/(k+'.otf')
 if not path.exists() or not (D/(k+'.chk')).exists() or not set(chars).issubset(set((D/(k+'.chk')).read_text())):
  f=TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-'+k+'.ttc',fontNumber=2)
  op=subset.Options();op.retain_gids=True
  s=subset.Subsetter(options=op);s.populate(text=chars)
  s.subset(f);f.save(path);(D/(k+'.chk')).write_text(chars)
 fonts.append(fitz.Font(fontfile=str(path)))
def rgb(c):return tuple(a/255 for a in bytes.fromhex(c)) if c else None
def m(x,y):return (x*pt,y*pt)
def B(x,y,w,h,fill,line=None,z=.25):p.draw_rect(fitz.Rect(m(x,y),m(x+w,y+h)),color=rgb(line),fill=rgb(fill),width=z*pt)
def L(x,y,u,v,c=ink,w=.35,dash=None):p.draw_line(m(x,y),m(u,v),color=rgb(c),width=w*pt,dashes=dash)
def T(x,y,s,z=3.84,c=ink,b=0,limit=185,a=0):
 w=fonts[b].text_length(s,fontsize=z)
 if w>limit:
  z*=limit/w;w=limit
  if z<3.4:print('small',z,s)
 assert all(fonts[b].has_glyph(ord(t)) for t in s)
 p.insert_text(m(x-a*w,y),s,fontname=['reg','bld'][b],fontsize=z*pt,color=rgb(c))
def sheet(d):
 global p
 p=d.new_page(width=210*pt,height=297*pt)
 for j in range(2):p.insert_font(fontname=['reg','bld'][j],fontbuffer=fonts[j].buffer)
 return p
