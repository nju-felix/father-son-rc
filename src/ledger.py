import xlsxwriter as xw
from model import *
book=xw.Workbook('out/DD01-balance.xlsx')
tab=book.add_worksheet('质量与位置')
tab.set_paper(9);tab.fit_to_pages(1,1);tab.set_margins(.32,.32,.45,.45);tab.hide_gridlines(2)
def style(bg,fg='173547',bold=False,size=10,num=False):
 return book.add_format({'bg_color':'#'+bg,'font_color':'#'+fg,'bold':bold,'font_size':size,'font_name':'Microsoft YaHei','valign':'vcenter','indent':1,'align':'right' if num else 'left','num_format':'0.00' if num else 'General','bottom':1,'bottom_color':'#DFE9EE'})
title=style('102F45','FFFFFF',True,15);th=style('0D6661','FFFFFF',True)
plain=style('FFFFFF');num=style('F4F7F9',num=True);inp=style('E0F0FF','005EA4',True,num=True);res=style('DDF4EC','00574D',True,num=True);warn=style('FFF0D7','803417',True)
tab.set_default_row(19)
for j,w in enumerate([24,11,11,11,11,12,14,19]):tab.set_column(j,j,w)
tab.set_row(0,32);tab.freeze_panes(5,1)
def row(i,t,f):tab.merge_range(f'A{i}:H{i}',t,f)
row(1,'DD–01     /     纸燕 660      电动版质量与重心试算',title)
row(2,'蓝格填整行的实测克数或新位置，空白沿用基线。X 从翼身前缘向后为正，电机在前缘外，坐标为负。',plain)
row(3,'设备用你们的秤读数。桨按两支均分，泡沫按 163 g / 张估算。所有位置仍是设计值，不能据此确认适航。',warn)
tab.write_row('A5',['部件','基准 g','基准 X','实测 g','改后 X','采用 g','力矩 g·mm','质量依据'],th)
for i,(name,m,x) in enumerate(items+[('其他新增件 1',0,0),('其他新增件 2',0,0)],6):
 tab.write('A'+str(i),name,plain);tab.write('B'+str(i),m,num);tab.write('C'+str(i),x,num)
 for k in 'DE':tab.write_blank(k+str(i),None,inp)
 tab.write_formula(f'F{i}',f'=IF(ISNUMBER(D{i}),D{i},B{i})',num,m)
 tab.write_formula(f'G{i}',f'=F{i}*IF(ISNUMBER(E{i}),E{i},C{i})',num,m*x)
 tab.write(f'H{i}',('面积折算' if i<=10 else '双桨均分' if i==13 else '设备称重' if i in (14,15,16,17,18) else '估算' if i<24 else '同时填 g 与 X'),plain)
for col,lo,hi in [('D',0,2000),('E',-200,750)]:
 tab.data_validation(f'{col}6:{col}25',{'validate':'decimal','criteria':'between','minimum':lo,'maximum':hi})
for i,t,f,c,note in [(27,'总重  g','=SUM(F6:F25)',mass,'包含电池、预留线束及木座等估值。与实物核对时避免重复计重。'),(28,'整机重心 X  mm','=IF(B27>0,SUM(G6:G25)/B27,"")',cg,'总力矩除以总质量。数值越大越靠后。'),(29,'翼载  g/dm²','=B27/23.28',mass/area,'按主翼投影 23.28 dm² 计算。'),(30,'电池后移 10 mm','=IF(B27>0,10*F17/B27,"")',1658/mass,'整机重心后移量，单位 mm。实际可移动范围要核对线束和绑带。')]:
 tab.write(f'A{i}',t,plain);tab.write_formula(f'B{i}',f,res,c);tab.merge_range(f'C{i}:H{i}',note,plain)
row(32,'用两台已去皮的秤交叉核对。同一平面前后支撑，记录支点位置，换位置再测一次。',th)
tab.write_row('A33',['断电拆桨，等重替代','前 X','前秤 g','后 X','后秤 g','合重 g','实测重心 X','实测减试算 X'],th)
for i in [34,35]:
 tab.write('A'+str(i),'第一次' if i==34 else '复测',plain)
 for k in 'BCDE':tab.write_blank(k+str(i),None,inp)
 for k,f in [('F',f'=IF(AND(COUNT(B{i}:E{i})=4,B{i}<D{i},C{i}>0,E{i}>0),C{i}+E{i},"")'),('G',f'=IF(ISNUMBER(F{i}),(B{i}*C{i}+D{i}*E{i})/F{i},"")'),('H',f'=IF(COUNT(G{i},B28)=2,G{i}-B28,"")')]:
  tab.write_formula(k+str(i),f,res,'')
row(37,'先确认桨夹是否已随电机称入。两秤复测时保持水平，模型不能碰到第三个支点。纸模型不使用本表。',warn)
book.close()
