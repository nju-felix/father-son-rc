"""Side-on servo trial only. Coordinates in mm, axes aft, up, left. No B drawing overwrite."""
import math
import numpy as np
import trimesh as tr

def wire(pts):
    sign = np.sign(pts[-1][2])
    return pts[:15] + [[x,z,y*sign] for x,z,y in
       [(328,9.7,204),(331,11,206.5),(335,13,208),(341,16.8,208.5),(347.5,16.8,208.5)]]

def assembly(side,sign,items,box,tube,add,hole):
    left = side == 'L'
    pre, name = ('02','左') if left else ('03','右')
    def part(k,n,desc,color,*shapes):
        add(k+side,n,name+desc,color,list(shapes))
    def B(x,h,d,l,t,w):
        # local height from upper wing surface
        return box(x,h+2.5,sign*d,l,t,w)
    def axis(x,h,a,b,r):
        return tube([x,h+2.5,a*sign],[x,h+2.5,b*sign],r)
    for a,d in [('I',201),('O',232)]:
        part('foot'+a,pre+a,'内垫条' if a=='I' else '外垫条','48A899',B(359,2.5,d,24,5,9))
    part('deck',pre,'椴木托板','E9AF61',B(359,6.5,216.5,24,3,40))
    part('film',pre+'P','薄防滑贴','89B539',B(359,8.15,216.5,20,.30,18))
    part('servo',items['servo'+side]['number'],'舵机 MG90S','1A3A59',
         B(359,14.3,216.5,23,12,22),axis(353,14.3,227.5,230.5,4.5))
    part('ear',pre+'E','原耳保留','2C5168',*[hole(B(x,14.3,220.5,5,12,2),
        [axis(x,14.3,218,223,1.1)]) for x in [345,373]])
    # Two closed loops around deck and case, NOT around the PP standoffs.
    for a,d in [('I',215.5),('O',224.5)]:
        belt=[B(359,4.55,d,25.8,.90,2.5),B(359,20.75,d,25.8,.90,2.5),
              B(346.55,12.65,d,.9,15.3,2.5),B(371.45,12.65,d,.9,15.3,2.5),
              B(367,22.85,d,5,3.3,4.4)]
        part('tie'+a,pre+'Z'+a,'内扎带' if a=='I' else '外扎带','F26933',
             tr.boolean.union(belt,engine='manifold'))
    end=232.5
    part('arm',items['arm'+side]['number'],'单臂与快调示意','88A2B3',
        axis(353,14.3,230.5,234,2.5),B(353,18.8,end,3.5,9,2),
        B(353,23.3,end,3,3.6,3))
    horn=tr.convex.convex_hull(np.array([[x,z,sign*(end+s)] for x,z in
           [(476,2.5),(490,2.5),(462,18),(466,18)] for s in [-1.1,1.1]]))
    part('horn',items['horn'+side]['number'],'前伸舵角示意','D7612B',horn)
    part('link',items['link'+side]['number'],'试位拉杆','526777',
         hole(tube([354.6,25.7,sign*end],[462.8,17.1,sign*end],.82),[horn,B(353,23.3,end,3,3.6,3),B(353,18.8,end,3.5,9,2)]))
    part('back','L5'+side,'舵角背板','DF832B',B(483,-5.6,end,14,1.2,10))
    part('tape','L4'+side,'舵面铰链带','22ABA2',B(464,.38,223.5,20,.37,309))
    # RT upper spar tape footprint. Draw separate from the steel and soft lead.
    part('mask','RT'+side,'压带边界','95D7C8',B(331.8,.10,216.5,8.4,.20,64),
         B(320.2,.10,216.5,8.4,.20,64))

def mass(rows):
    for row in rows:
        if row[0] in ('servoL','servoR'):
            row[4]='16.8'
    rows[:]=[r for r in rows if r[0] not in ('seatL','seatR')]
    for s,n in [('L','左'),('R','右')]:
        rows.extend([
            ['deck'+s,n+'托板',24*40*9/5000,359,9,'按木板 100×50 暂计 9 g'],
            ['pads'+s,n+'两条 PP',2*24*9*163/450000,359,5,'按 900×500 实称 163 g 折算'],
            ['ties'+s,n+'双扎带及薄贴',.7,359,16,'每侧暂留 0.7 g，非实测。胶差、附线另称。']])
