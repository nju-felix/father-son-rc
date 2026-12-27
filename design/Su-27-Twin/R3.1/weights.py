"""A measurement workbook with separate scenario lists and cached formula results."""
import xlsxwriter
from design import *
out=xlsxwriter.Workbook(ROOT/'Su27-R31-balance.xlsx')
def fmt(bg,col='17364A',bold=False,num=False,z=10):
    return out.add_format(dict(bg_color='#'+bg,font_color='#'+col,font_name='Microsoft YaHei',
        font_size=z,bold=bold,valign='vcenter',align=('right' if num else 'left'),
        indent=1,num_format=('0.0' if num else 'General'),bottom=1,bottom_color='#DEE8EA'))
dark=fmt('103449','FFFFFF',True,z=14); title=fmt('006960','FFFFFF',True)
plain=fmt('FFFFFF'); hint=fmt('E4F4EE'); hot=fmt('FFF0DF','9E3B21',True)
blue=fmt('DFEFFF','155391',True,True);num=fmt('F2F6F8',num=True);val=fmt('FFFFFF',num=True)
result=fmt('BBE9D9','004E45',True,True)
def grid(name,widths,rows):
    s=out.add_worksheet(name);s.hide_gridlines(2);s.set_paper(9);s.set_margins(.3,.3,.4,.4)
    s.fit_to_pages(1,1);s.center_horizontally();s.print_area(0,0,rows-1,len(widths)-1)
    s.set_default_row(18);s.set_row(0,30)
    for i,w in enumerate(widths):s.set_column(i,i,w)
    return s
def inp(s,pos,maxval=3000):
    s.write_blank(pos,None,blue)
    s.data_validation(pos,{'validate':'decimal','criteria':'between','minimum':0,'maximum':maxval})
def F(s,at,exp,cache='',style=result):s.write_formula(at,'='+exp,style,cache)
a=grid('对照和实测',[23,16,17,18,18],31);a.set_default_row(23)
def merged(row,txt,sty=hint):a.merge_range('A%d:E%d'%(row,row),txt,sty)
merged(1,'苏-27   /   R3.1    ·    质量与重心试验',dark)
merged(2,'蓝格填实测值。先称同批单张板、单片木料和一根碳杆。下两张表可逐件覆盖。')
merged(3,'X 从原机头向后量，默认值是台架估算。计算没有判定飞行安全的功能。',hot)
for j,lab,note in [(4,'整板 900 × 500','g    留空按实测 163 g，一整张 5 mm 板。'),(5,'木料 100 × 50','g    留空按 9 g，假定实厚 3 mm，改质量不改变几何。'),(6,'碳杆每米','g    留空按直径 3、密度 1.55 g/cm³，非整米先折算。')]:
    a.write('A'+str(j),lab,plain);inp(a,'B'+str(j));a.merge_range(f'C{j}:E{j}',note,plain)
a.write_row('A8',['比较项','总重 g','重心 X','投影载荷 g/dm²','与 X585.4 差值'],title)
for j,(tag,twin) in enumerate([('单舱对照',False),('双舱试排',True)],9):
    parts=items(twin);mass,x=balance(parts)
    a.write(f'A{j}',tag,plain)
    F(a,f'B{j}',f"'{tag}'!B3",mass)
    F(a,f'C{j}',f'IF(B{j}>0,\'{tag}\'!D3,"")',x)
    F(a,f'D{j}',f'IF(B{j}>0,B{j}/43.614,"")',mass/43.614)
    F(a,f'E{j}',f'IF(B{j}>0,585.4-C{j},"")',585.4-x)
    s=grid(tag,[27,9,11,11,12,12,12,12,15],len(parts)+8)
    s.freeze_panes(5,1)
    s.merge_range('A1:I1','R3.1   /   '+tag+'   ·   输入同组总质量和该组重心 X',dark)
    s.merge_range('A2:I2','蓝格可编辑。蓝格留空使用估算，确实没装填质量 0。额外件要同时填重量和 X。',hint)
    s.write('A3','总重 g',plain);s.write('C3','重心 X',plain)
    s.merge_range('E3:I3','X 坐标单位 mm，称 = 按实测装机数量计。',hot)
    s.write_row('A5',['部件','依据','质量 g','实重 g','实测 X','采用 g','采用 X','估计 X','力矩 g·mm'],title)
    s.merge_range('A4:I4','C 和 H 是基准，D 和 E 填实测，F 和 G 为采用值。整板等材料的称重统一在首页填写。',hint)
    for i,(name,g,loc,t) in enumerate(parts+[('其他加装件 1',0,0,'补'),('其他加装件 2',0,0,'补')],6):
        s.write(f'A{i}',name,plain);s.write(f'B{i}',t,plain)
        if t in '板木杆':
            n,std={'板':(4,163),'木':(5,9),'杆':(6,math.pi*1.5**2*1.55)}[t]
            ref=f"'对照和实测'!$B${n}"
            F(s,f'C{i}',f'{g}*IF(ISNUMBER({ref}),{ref}/{std},1)',g,num)
        else:s.write(f'C{i}',g,num)
        s.write(f'H{i}',loc,num)
        inp(s,f'D{i}');inp(s,f'E{i}',1200)
        F(s,f'F{i}',f'IF(ISNUMBER(D{i}),D{i},C{i})',g,val)
        F(s,f'G{i}',f'IF(ISNUMBER(E{i}),E{i},H{i})',loc,val)
        F(s,f'I{i}',f'F{i}*G{i}',g*loc,val)
    F(s,'B3',f'SUM(F6:F{i})',mass)
    F(s,'D3',f'IF(B3>0,SUM(I6:I{i})/B3,"")',x)
merged(11,'正差表示重心在平板模型中性点之前。实际中性点未知，正差也不等于允许飞行。',hot)
merged(13,'实物验证   /   断电拆桨，以等质量假块代替电池、桨及未装件',title)
merged(14,'放两台去皮的秤，横向宽支撑托住机身前后两处。模型保持水平，其他位置不接触桌面。')
a.write_row('A15',['实际布置','前支点 X','前读数 g','后支点 X','后读数 g'],title)
for i,k in enumerate(['单舱对照','双舱试排'],16):
    a.write(f'A{i}',k,plain)
    for t in 'BCDE':inp(a,t+str(i))
    a.write(f'A{i+3}',k,plain)
    F(a,f'B{i+3}',f'IF(AND(COUNT(B{i}:E{i})=4,B{i}<D{i},MIN(C{i},E{i})>0),C{i}+E{i},"")')
    F(a,f'C{i+3}',f'IF(ISNUMBER(B{i+3}),(B{i}*C{i}+D{i}*E{i})/B{i+3},"")')
    F(a,f'D{i+3}',f'IF(ISNUMBER(B{i+3}),B{i+3}-B{i-7},"")')
    F(a,f'E{i+3}',f'IF(COUNT(C{i+3},C{i-7})=2,C{i+3}-C{i-7},"")')
a.write_row('A18',['检查结果','实重 g','实测 X','实重减估重','实测 X 减估算'],title)
merged(22,'两支点要分处重心前后。缺数、顺序不对或有一秤读零时，结果留空。换支点复测一次。')
merged(23,'单舱和双舱工作表独立。若比较相同设备，请在两张表都输入其重量。')
merged(24,'双舱测试只多放一个等重块和第二组托盘。不要把两块实物电池接到 XT60 一分二线上。',hot)
merged(26,'备忘   /   两方案的分线重量假设不同。胶量、线束、紧固件和支座的实重可能明显改变结果。')
merged(27,'机头问题不能靠随意加配重解决。如仍尾重，应重新检查结构、载荷和动力，再由有经验的飞手复核。')
merged(29,'复称后暂停两组动力装机。单舱六类设备 432.5 g，双桨合称 13.5 g，桨夹是否计入待核。',hot)
merged(30,'电机重量已含支架和螺丝。木座、胶和线材暂估。不能套用旧版 R3 的机头配重。')
out.close()
