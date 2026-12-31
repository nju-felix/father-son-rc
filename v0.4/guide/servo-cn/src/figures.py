"""Original vector diagrams. Coordinates refer to the layout of the instructions, not machining."""
ink='#163849';teal='#00736e';rust='#b54816';blue='#225fa3';pale='#d6ede7';wood='#f4cf94';orange='#eb7d38';light='#ffffff'
def line(a,b,c,d,color=ink,w=3,dash=''):
    return f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-dasharray="{dash}"/>'
def box(x,y,w,h,col=light,edge=ink,r=4):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" stroke-width="2" stroke="{edge}" fill="{col}"/>'
def dot(x,y,r=5,c=rust):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def label(x,y,s,c=ink,size=20,anchor='middle'):
    return f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" text-anchor="{anchor}" font-weight="650">{s}</text>'
def arrow(a,b,x,y,c=teal,w=4):
    from math import hypot
    h=hypot(x-a,y-b)
    u,v=(x-a)/h,(y-b)/h
    return line(a,b,x,y,c,w)+poly([(x+u,y+v),(x-11*u+5*v,y-11*v-5*u),(x-11*u-5*v,y-11*v+5*u)],c,c)
def poly(points,c=light,b=ink):
    return '<polygon points="'+' '.join(f'{x},{y}' for x,y in points)+f'" fill="{c}" stroke="{b}" stroke-width="2"/>'
def fig(content,h,caption):
    return f'<figure><svg role="img" aria-label="{caption}" viewBox="0 0 600 {h}" xmlns="http://www.w3.org/2000/svg">{content}</svg><figcaption>{caption}</figcaption></figure>'
def directions():
    out=''
    for i,(a,l,r) in enumerate([('后拉',1,1),('前推',-1,-1),('左打',1,-1),('右打',-1,1)]):
        x=8+(i%2)*298;y=6+111*(i//2)
        out+=box(x,y,286,103,light,'#ccdde1',10)+label(x+143,y+25,a,ink,21)
        out+=line(x+20,y+64,x+266,y+64,'#b4cbd0',2,'6 5')
        out+=poly([(x+129,y+66),(x+143,y+39),(x+157,y+66)],ink)
        for cx,sgn,side in [(x+71,l,'左'),(x+215,r,'右')]:
            col=teal if sgn==1 else rust
            out+=line(cx-48,y+64-sgn*13,cx+48,y+64-sgn*13,col,6)
            out+=arrow(cx,y+64+sgn*15,cx,y+64-sgn*15,col,4)
            out+=label(cx,y+(98 if sgn==1 else 43),side+('上' if sgn==1 else '下'),col,18)
    return fig(out,232,'站在机尾，机头朝前。横虚线代表各自中位，箭头表示活动舵面后边缘移动的方向。')
def radio():
    s=box(95,16,410,222,ink,ink,32)
    for x,y in [(188,86),(412,86)]:
        s+=dot(x,y,57,'#416374')+dot(x,y,48,'#102530')+line(x-35,y,x+35,y,'#acc4cf',2)+line(x,y-35,x,y+35,'#acc4cf',2)
    s+=dot(188,120,12,orange)+dot(412,86,12,'#50d1bb')
    s+=label(300,50,'FS-i6X',light,22)+label(300,79,'左手油门','#acebdc',17)
    s+=box(196,150,208,77,'#deefdf','#0e2532',7)+label(300,183,'DD01',ink,24)+label(300,210,'模型主画面',teal,18)
    for x,y,t in [(115,151,'UP'),(115,194,'DOWN'),(413,151,'OK'),(413,194,'CANCEL')]:
        s+=box(x,y,72,32,'#e3f1f3',ink,6)+label(x+36,y+22,t,ink,16)
    s+=label(52,73,'左杆',teal)+label(52,101,'最低',teal)+label(549,73,'右杆',teal)+label(549,101,'居中',teal)
    s+=label(54,175,'上 / 加',ink,17)+label(54,218,'下 / 减',ink,17)+label(548,175,'进 / 选',ink,17)+label(548,218,'退 / 存',ink,17)
    return fig(s,253,'按键示意。下文的「确认」对应右上 OK，「取消」对应右下 CANCEL。按键以外壳印字为准。')
def installed():
    s=label(300,25,'机头 ↑',teal)+line(300,39,300,253,'#90b2b9',2,'6 6')
    s+=line(18,57,582,57,ink,5)+label(100,42,'上横碳杆',ink,18)
    for k,x in enumerate([154,446]):
        sg=[-1,1][k];y=[125,87][k];a=x+sg*51
        s+=box(x-37,70,74,73,'#324d60',ink,8)+box(x-32,86,64,40,'#e3dcca','#dfd6bf')
        s+=label(x,113,('左舵机','右舵机')[k],ink,18)
        s+=line(x+sg*36,y,a,y,ink,9)+dot(a,y,7,orange)+label(x-sg*83,114,('轴靠后','轴靠前')[k],rust,18)
        s+=box(x-128,203,256,48,pale,teal)+line(x-125,203,x+125,203,teal,3,'6 4')
        s+=line(a,y,a,224,blue,4)+box(a-10,215,20,23,wood,rust,3)+dot(a,225,4,rust)
        s+=label(x-sg*28,235,('左舵面 EL','右舵面 ER')[k],ink,19)
        s+=label(a-sg*58,177,('量左杆','量右杆')[k],blue,18)
    s+=label(300,275,'机尾  ·  站在这里看',teal,19)
    return fig(s,289,'依照片重画，已转成机头朝上。轴位前后差、杆长和胶层强度均待实测。示意图不作钻孔模板。')
def wires():
    s=box(211,20,178,218,ink,ink,11)+label(300,51,'FS-iA6B',light,22)
    for i,(t,c) in enumerate([('信号 S',light),('＋','#ffae85'),('−','#afebe1')]):
        s+=label(256+i*52,83,t,c,17)
    for i,(name,tag,col) in enumerate([('右舵机','接收机 1',teal),('左舵机','接收机 2',blue),('电调三芯','接收机 3',rust)]):
        y=111+i*46
        s+=box(14,y-18,127,36,light,col,7)+label(78,y+7,name,col)
        s+=line(141,y,212,y,col,4)
        for n,c in enumerate([wood,'#fc8459','#b8d3de']):s+=dot(256+52*n,y,8,c)
        s+=line(389,y,430,y,col,3)+label(506,y+7,tag,col)
    s+=label(105,37,'按线追到舵机',ink,19)+label(495,37,'按外壳认编号',ink,19)
    return fig(s,255,'接线关系示意，针排已转绘。只按实物的通道号和 S、＋、− 接线，不按本图的左右顺序插。')
def linkage():
    s=label(77,30,'机头方向',teal)+arrow(206,23,137,23)+label(530,30,'机尾方向',teal)+arrow(395,23,462,23)
    s+=box(17,183,384,15,light,ink,2)+poly([(404,183),(581,183),(581,198),(418,198)],pale,teal)
    s+=box(377,178,54,5,'#2b9b98',teal,1)
    s+=box(51,130,137,50,ink,ink)+label(88,162,'MG90S',light,17)
    s+=line(129,152,129,81,'#2c6584',13)+dot(129,152,7,light)+dot(129,84,6,wood)
    s+=line(119,79,129,79,rust,4)+line(129,79,129,86,rust,4)+line(129,86,528,111,ink,4)
    s+=poly([(446,180),(512,180),(480,107),(461,107)],wood,rust)+box(460,98,28,24,'#efa743',rust)
    s+=line(474,85,474,98,rust,5)+line(465,85,483,85,rust,4)+box(446,199,66,7,wood,rust,1)
    s+=label(117,62,'Z 弯穿摇臂孔',rust,19)+label(298,75,'直钢丝',ink,19)+label(474,66,'快调器顶丝',rust,19)
    s+=label(450,148,'舵角',ink,17,'end')+label(132,227,'壳体固定在主翼',ink,18)+label(384,227,'铰链',teal,18)+label(492,227,'背板',rust,18)
    return fig(s,245,'侧视，按照片可见的舵角端快调器绘制。两端必须能转动，顶丝只锁直钢丝。具体防脱件看套件。')
def ruler():
    s=box(17,119,293,15,light,ink,1)+poly([(314,119),(556,119),(556,134),(323,134)],pale,teal)
    s+=line(312,118,552,62,teal,6)+line(312,125,552,181,rust,5)+line(221,119,588,119,'#6b8b9e',2,'7 5')
    s+=dot(312,119,6,ink)+label(310,166,'铰链轴',ink,19)
    s+=label(135,58,'同一侧、同一测点',ink,20)+label(136,91,'以中位读数为零',teal,20)
    s+=label(423,60,'上偏 ＋',teal)+label(428,200,'下偏 −',rust)
    s+=box(558,24,29,191,wood,ink,1)
    for i in range(19):s+=line(559,29+10*i,578 if i%3==0 else 569,29+10*i,ink,1.8)
    s+=arrow(537,113,537,71,teal)+arrow(537,127,537,173,rust)
    s+=label(137,184,'尺子固定在旁边',ink,19)+label(137,211,'不要挡住舵面',ink,19)
    return fig(s,236,'侧视测量示意。直尺与固定翼面垂直，靠近后缘但不接触。虚线为本次回中基准，不代表首飞角度。')
