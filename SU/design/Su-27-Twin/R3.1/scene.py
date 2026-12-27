"""Export a small, local Three.js fitting viewer with the same R3.1 coordinates."""
from design import *
from shapely.geometry import Polygon
from shapely.ops import split
import subprocess
def scene():
    objects=[]
    def add(group,label,shape,values,color):
        objects.append([group,label,shape,values,color])
    def pl(g,n,p,axis,h,t,col):
        add(g,n,axis,[list(p.exterior.coords)[:-1],h,t],col)
    def box3(g,n,x,X,y,Y,z,Z,col):
        add(g,n,'box',[x,X,min(y,Y),max(y,Y),z,Z],col)
    def rod(g,n,start,end,col='#263949',radius=1.5):
        add(g,n,'rod',[start,end,radius],col)
    def shift(p,x,y):return translate(p,xoff=x,yoff=y)
    sky='#90bce2'; sea='#61c9bc'; cream='#ffd994'; woodc='#efb56d'; dark='#163852'; warm='#ed6037'; mint='#248c81'
    def xy_foam(g,n,x,X,y,Y,z,h=5,col=cream):
        box3(g,n,x,X,y,Y,z,z+h,col)
    pl('base','N',b.nose,'xy',-2.5,5,cream)
    pl('nose','NT',b.nose.intersection(box(0,-100,100,100)),'xy',2.5,5,woodc)
    pl('nose','NK',Polygon([(5,-2.5),(560,-2.5),(560,-27.5),(140,-27.5),(5,-14.5)]),'xz',-2.5,5,cream)
    rod('nose','KR',(145,0,-29),(555,0,-29))
    rod('spar','G1',(680,-400,4),(680,400,4))
    rod('spar','G5',(925,-115,4),(925,115,4),warm)
    rod('join','G4',(G4X,-110,G4Z),(G4X,110,G4Z),warm)
    for n,x0,x1 in [('Q1',120,154),('Q2',166,212),('Q3',224,246),('Q4',248,280),('Q5',292,338),('Q6',350,374)]:
        xy_foam('seat',n,x0,x1,-22,22,2.5)
    xy_foam('dummy','前挡缓冲',110,120,-22,22,2.5,38,'#becbd0')
    for i,(x,px,strap) in enumerate([(125,140,(160,218)),(251,266,(286,344))],1):
        xy_foam('seat','BT'+str(i),px,px+100,-17.5,17.5,7.5,3,woodc)
        xy_foam('dummy','防磨软垫',px,px+100,-17.5,17.5,10.5,2,'#cedeec')
        xy_foam('dummy','前伸支撑',x,px,-17.5,17.5,7.5,5,'#cedeec')
        xy_foam('dummy','等重块 '+('A' if i==1 else 'B'),x,x+106,-17.5,17.5,12.5,27,blue if i==2 else mint)
        for a in strap:
            xy_foam('dummy','绑带',a-5,a+5,-19.25,19.25,39.5,2,dark)
            xy_foam('dummy','绑带下沿',a-5,a+5,-19.25,19.25,5.75,1.75,dark)
            for s in (1,-1):box3('dummy','绑带',a-5,a+5,17.5*s,19.25*s,7.5,39.5,dark)
    box3('cockpit','E0',105,110,-24,24,2.5,54.5,cream)
    box3('cockpit','E2',755,760,-29,29,2.5,27.5,cream)
    xy_foam('lid','H0',105,140,-29,29,54.5,5,dark)
    xy_foam('lid','H',140,380,-34,34,54.5,5,dark)
    pl('lid','K',Polygon([(380,54.5),(760,27.5),(760,32.5),(380,59.5)]),'xz',-34,68,sky)
    xy_foam('gear','iA6B',396,444,-13.5,13.5,2.5,15,dark)
    w=b.wing;areas=[]
    for u,v,U,V,t in b.HINGES_RIGHT:
        w,surface=sorted(split(w,LineString([(u,v),(U,V)])).geoms,key=lambda p:-p.area)
        areas.append(surface)
    for s in (1,-1):
        left=s==1;id0='A' if left else 'B';color=sea if left else sky
        for n,sh in zip(('W','AIL','ELE'),(w,*areas)):
            pl('base',id0+' / '+n,sh if left else b.mirror(sh),'xy',-2.5,5,color if n=='W' else ('#46aa9f' if left else '#6598cb'))
        pl('fin',id0+' / F',Polygon([(740,2.5),(1010,2.5),(1010,170.5),(930,170.5)]),'xz',s*125-2.5,5,color)
        pl('cockpit','S'+('1' if left else '2'),Polygon([(140,2.5),(678,2.5),(678,6),(682,6),(682,2.5),(760,2.5),(760,27.5),(380,54.5),(140,54.5)]),'xz',s*31.5-2.5,5,cream)
        pl('cockpit','NB'+('1' if left else '2'),shift(D['NB1'],105,2.5),'xz',s*26.5-2.5,5,woodc)
        box3('gear',id0+' / ESC',191,249,34*s,50*s,14,40,warm)
        rod('join','G2'+id0,(330,s*85,-4),(1040,s*85,-4),blue)
        rod('spar','G3'+id0,(855,145*s,4),(938,325*s,4))
        for k,(x,X,y,Y,z,Z) in blocks().items():
            if k in ('in1','in2','in3','floor','out'):
                box3('floor' if k=='floor' else 'duct',id0+' / '+k,x,X,y*s,Y*s,z,Z,cream)
            if k in ('UP','FW','BR','L','W'):
                box3('upper' if k in ('UP','FW') else 'join',id0+' / '+k,x,X,y*s,Y*s,z,Z,woodc if k in ('UP','FW') else ('#ffc54b' if k=='BR' else '#53b7ac'))
        for gy in [75,115]:
            pl('upper','PY'+str((1 if gy==75 else 2)+(0 if left else 2)),Polygon([(940,5.5),(1040,5.5),(1040,82.5)]),'xz',gy*s-2.5,5,cream)
        dx,dz=5*77/math.hypot(77,100),5*100/math.hypot(77,100)
        pl('upper','PC'+('1' if left else '2'),Polygon([(940,5.5),(1040,82.5),(1040-dx,82.5+dz),(940-dx,5.5+dz)]),'xz',95*s-22.5,45,sky)
        rod('motor','A2208',(1043,95*s,50),(1072,95*s,50),warm,14.2)
        rod('motor','轴线',(1072,95*s,50),(1080,95*s,50),dark,3)
        add('disk','纸圆盘 Ø152.4','disk',[1080,95*s,50,76.2],warm)
        for u,v in [(600,245),(908,204)]:box3('servo','MG90S',u-11.5,u+11.5,s*(v-6),s*(v+6),2.5,25.5,dark)
    return objects
blue='#347aca'
if __name__=='__main__':
    validate()
    data=json.dumps(scene(),ensure_ascii=False)
    subprocess.run(['node','build.mjs'],input=data,text=True,check=True,cwd=ROOT)
