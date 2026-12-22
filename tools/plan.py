from pathlib import Path
out = Path(__file__).resolve().parents[1] / 'build'
out.mkdir(exist_ok=True)
from plan_data import phases, weeks, A, B, C, D
import xlsxwriter as x
w=x.Workbook(out / 'FS-D-Nanjing.xlsx')
def fmt(bg,fg,size=11,**k):
 return w.add_format(dict(font_name='Microsoft YaHei',font_size=size,bg_color=bg,font_color=fg,valign='vcenter',text_wrap=True,**k))
head=fmt('#15344F','white',16,bold=True,indent=1)
t=fmt('#086C69','white',bold=True,align='center')
s=fmt('#E7F3F1','#164D50',10,indent=1)
v=fmt('#F2F6FA','#193952',10,indent=1,bottom=1,bottom_color='white')
u=fmt('#FFF1DA','#91451F',10,indent=1)
def num(edit=False,style='#,##0.0'):
 return fmt('#E6F1FF' if edit else '#E0F2EC','#005CAD' if edit else '#00614B',11,align='center',num_format=style,bottom=1,bottom_color='white')
inp=num(True);out=num();pct=num(True,'0.0%');po=num(False,'0.0%');ev=num(True,'0');red=fmt('#FFE1DF','#9C2A18')
def page(name,title,sub,widths,last):
 global sh,n
 sh=w.add_worksheet(name);sh.hide_gridlines(2);sh.set_paper(9);sh.set_landscape();sh.fit_to_pages(1,1);sh.center_horizontally()
 sh.set_margins(.26,.26,.3,.4);sh.set_default_row(24);sh.freeze_panes(4,1)
 n=len(widths)
 for j,d in enumerate(widths):sh.set_column(j,j,d)
 sh.print_area(0,0,last-1,n-1)
 bar(1,title,head,35);bar(2,sub,s,29)
def bar(i,text,style=s,h=24):
 sh.merge_range(i-1,0,i-1,n-1,text,style);sh.set_row(i-1,h)
def row(i,items,sty=t):
 for j,z in enumerate(items):sh.write(i-1,j,z,sty)
def f(cell,formula,val,style=out):sh.write_formula(cell,'='+formula,style,val)
from xlsxwriter.utility import xl_col_to_name
form=num(True,'General'); money=num(False,'#,##0');cost=num(True,'#,##0')
navy=fmt('#183952','white',11,bold=True,indent=1)
sub=fmt('#E1F0EB','#00675F',10,bold=True,indent=1)
date=num(True,'yyyy-mm-dd')
dt=num(False,'mm-dd')
def cell(i,j,value,style=v):sh.write(i-1,j,value,style)
def dropdown(ran,values):
 sh.data_validation(ran,{'validate':'list','source':values})
 sh.conditional_format(ran,{'type':'text','criteria':'containing','value':values[-1],'format':sub})
def calc(i,j,formula,val,style=money):f(xl_col_to_name(j)+str(i),formula,val,style)
page('总览','D    /    父子航空工作室     •     24 个周末，从原创草图到特技验证','建议每周末成人投入 3–5 小时，孩子每次参加 20–30 分钟。蓝格可编辑。填入第一个周六，后续日期自动生成，留空也可。',[18,20,29,30,39],19)
row(3,['首个周六',None,'项目上限（人民币）',10000,'计划为相对周次，时间可顺延。'],s);cell(3,1,None,date);cell(3,3,10000,cost)
row(4,['计划支出','未分配预算','累计实付','现金剩余','完成周末数  /  共 24 次'])
def ref(sheet,cell):return "'"+sheet+"'!"+cell
shops=['采购AB','采购CD']
for j,k,default in [(0,'E',8800),(2,'F',0)]:
 calc(5,j,'+'.join(ref(sn,k+str(i)) for sn,i in zip(shops,[22,18])),default)
f('B5','D3-A5',1200,money);f('D5','D3-C5',10000,money)
f('E5','+'.join('COUNTIF('+ref(sn,'G5:G16')+',"完成")' for sn in ['周末01-12','周末13-24']),0,money)
for cellno in ['B5','D5']:sh.conditional_format(cellno,{'type':'cell','criteria':'<','value':0,'format':red})
row(6,['阶段 / 周末','预算上限示例','目标','通过条件','未通过时'])
for j,(name,target,gate,alt) in enumerate(phases):
 i=7+j;row(i,[f'{j+1}  {name}\nW{j*4+1:02} – W{j*4+4:02}',0,target,gate,alt],v);sh.set_row(i-1,49);cell(i,0,f'{j+1}  {name}\nW{j*4+1:02} – W{j*4+4:02}',sub)
 if j in [0,1,2,5]:
  rg={0:'E5:E13',1:'E14:E21',2:'E5:E15',5:'E16:E17'}[j]
  calc(i,1,'SUM('+ref(shops[int(j>=2)],rg)+')',[2800,2600,1900,0,0,1500][j])
 else:cell(i,1,'用已列预算',s)
bar(13,'设计方向    /    1.2 米上单翼、常规尾翼、轻质泡沫机身。用低矮座舱罩、折线色带和机徽表现未来感，翼底高对比方便辨向。',s,26)
bar(14,'使用方法    /    先看周末计划，再按编号查采购。已拥有的物品数量改 0。每次顺延，在对应周的“延后”填新增周数，后面日期一起更新。',s,26)
bar(15,'预算说明    /    记录已付总额，未报价项目是预算占位。两次教练费用统一列在第一阶段。新增费用填“采购CD”末尾的追加栏。',s,26)
bar(16,'优先级    /    先保教练训练、结构与电气安全，再买 3D 打印机。用代打时把 B03、B04 数量设为 0，并将代打费用记入追加栏。',s,26)
bar(17,'放飞原则    /    第 16 周是备选首飞日。试飞员、场地、天气、结构或电控任一条件不满足就推迟。第 24 周允许停在仿真或验证阶段。',u,26)
bar(18,'成人负责切割、打磨、焊接、打印机、锂电和所有带桨测试。孩子做外观、称量、模拟训练和观察，通电调试时在隔离区外。',u,26)
bar(19,'本表配合 FS-01 v0.1 布局草案，不能代替结构施工图与放飞批准。模拟器练习和实飞能力分开评估。',s,23)
for h in range(2):
 lo=h*12+1;hi=lo+11; sn=f'周末{lo:02}-{hi:02}'
 page(sn,f'W{lo:02} – {hi:02}    /    '+['从选型到无桨联调','从接管测试到特技验证'][h],'日期为计划周六。延后填整数周数，影响本周及之后的计划。建议每周另练 2 次模拟器，每次 15 分钟。',[11,8,19,48,30,37,13],18)
 bar(3,['01–04  选型与学飞      /      05–08  验证设计      /      09–12  造机与安装','13–16  验证与首飞      /      17–20  父子双控      /      21–24  进阶特技'][h],sub)
 row(4,['周六','延后','周次 / 事项','爸爸负责','孩子可以做','本周交付或判断','状态'])
 for j,(title,adult,kid,gate,order) in enumerate(weeks[lo-1:hi]):
  i=j+5;wk=lo+j;sh.set_row(i-1,46)
  base=ref('总览','B3') if wk==1 else (ref('周末01-12','A16') if wk==13 else f'A{i-1}')
  calc(i,0,f'IF(ISNUMBER({base}),{base}+7*(B{i}+{int(wk!=1)}),"")','',dt)
  cell(i,1,0,ev);cell(i,2,f'W{wk:02}  {title}\n{order}',sub if j%4<2 else s)
  for k,z in enumerate([adult,kid,gate],3):cell(i,k,z)
  cell(i,6,'未开始',form)
 sh.data_validation('B5:B16',{'validate':'integer','criteria':'>=','value':0});dropdown('G5:G16',['未开始','进行中','等天气','待返工','完成'])
 bar(17,['每周留一张照片和一个参数。引擎、舵机和电池在图纸中先按候选件预留位置，核定实重和供电再下单。','在成熟教练机上练双控可以提前。未经验证的原型机不得交给孩子操纵。发生异常先停止，找出原因并重新检查。'][h],u)
 bar(18,'天气或到货延误时，改练模拟器、做纸样、复盘记录。阶段的通过条件见“总览”。')
for j,(sn,items,total) in enumerate(zip(shops,[('A',A,'B',B),('C',C,'D',D)],[5400,3400])):
 first,a0,second,b0=items;data0=a0+b0;last=[22,18][j]
 assert sum(r[2]*r[3] for r in data0)==total
 page(sn,['采购 A + B    /    训练、工具与试件','采购 C + D    /    机载设备、动力与进阶'][j],'蓝格可改。数量按件、套或批填写。单价为预算估算，未经实时询价。实付填写该行累计金额。数量设为 0 表示不再采购。',[9,24,68,8,12,13,12,13],last+2)
 bar(3,['A  训练与基础工具     /     B  材料、工装与可选打印机。优先借用或代打。','C  首架机设备     /     D  第二代预留。采购前先查兼容性，再登记实际成交金额。'][j],sub)
 row(4,['编号','品类','规格与购买条件','数量','计划小计','实付合计','预算单价','进度'])
 for k,(name,note,q,p) in enumerate(data0):
  i=k+5;code=first+f'{k+1:02}' if k<len(a0) else second+f'{k-len(a0)+1:02}'
  sh.set_row(i-1,32 if j==0 else 36);cell(i,0,code,sub);cell(i,1,name);cell(i,2,note);cell(i,3,q,ev);calc(i,4,f'D{i}*G{i}',q*p);cell(i,5,None,cost);cell(i,6,p,cost);cell(i,7,'待确认',form)
 dropdown(f'H5:H{last-1}',['待确认','借用','不买','已下单','已到货'])
 for column in 'DFG':sh.data_validation(f'{column}5:{column}{last-1}',{'validate':'decimal','criteria':'>=','value':0})
 row(last,['合计','','','',None,None,'',''],s)
 for col in ['E','F']:f(f'{col}{last}',f'SUM({col}5:{col}{last-1})'+(f'+SUM({col}19:{col}20)' if j else ''),total if col=='E' else 0,money)
 if j:
  for i,extra in [(19,'追加课时及场地'),(20,'返工、运费、代打等')]:
   cell(i,0,'追加',u);cell(i,1,extra);cell(i,2,'按需在右侧填入追加预算和实付累计，两者均计入合计。',u);cell(i,4,0,cost);cell(i,5,None,cost)
 else:
  bar(23,'本周只需联系教练、确定场地、下载模拟器。不要按品牌名直接购买两台遥控器，同品牌也要核实教练模式。',u)
  bar(24,'借用、跳过或已有物品时，请同时把数量改为 0。单价不含未列出的运费；可在“采购CD”记录追加。')
page('重量与重心','计算    /    重量、重心与电池位置      •      单架飞机','蓝格是输入。预填仅为设计假设。x 从机头基准向尾部量，填写每项自身的重心位置。电池只计上机的一块。',[23,14,17,18,57],23)
row(3,['主翼前缘 x (mm)',240,'弦长 (mm)',220,'矩形主翼。翼展和重心试算比例在下方修改。'],s)
sh.write('B3',240,inp);sh.write('D3',220,inp)
row(4,['部件','重量 g','位置 x (mm)','力矩 g·mm','测量说明'])
data=[('主翼与翼梁',240,340,'含接头和蒙皮，另计副翼舵机。'),('机身',155,425,'含防火墙、电池托板及固定件。'),('尾翼总成',50,845,'尾部增重对整机重心影响很大。'),('起落架',45,330,'仅为等效质量位置，安装点还需检查防翻。'),('电机、桨与桨座',85,35,'静态测平衡时断电，上桨后按完整飞行构型复核。'),('电调与电源线',40,125,'用实际走线位置估算。'),('动力电池',200,185,'移动此项看下方变化。位置取电池中心。'),('尾舵舵机',22,170,'假定前置，长连杆另计。'),('副翼舵机',22,406,'左右两只合计。'),('接收机和线材',15,325,'计入延长线。'),('连杆、胶及零件',46,360,'按实际情况拆分到下一行。'),('增补',0,0,'可填入日志记录器等。')]
for i,(name,m,xp,note) in enumerate(data,5):
 row(i,[name,m,xp,None,note],v);sh.write(f'B{i}',m,inp);sh.write(f'C{i}',xp,inp);f(f'D{i}',f'B{i}*C{i}',m*xp)
m=sum(a[1] for a in data);mo=sum(a[1]*a[2] for a in data);cg=mo/m
row(17,['总重 / 重心 / 力矩',None,None,None,'C17 是整机重心相对机头的距离。'],s)
f('B17','SUM(B5:B16)',m);f('D17','SUM(D5:D16)',mo);f('C17','IF(B17>0,D17/B17,"")',cg)
row(18,['试算重心比例',.25,'当前比例',None,'25% 仅是初值。须结合全机静稳定性复核。'],s);sh.write('B18',.25,pct);f('D18','IF(AND(B17>0,D3>0),(C17-B3)/D3,"")',(cg-240)/220,po)
row(19,['目标 x (mm)',None,'电池移动 mm',None,'负数向机头移，正数向机尾移。仅移动电池时适用。'],s)
f('B19','B3+B18*D3',295);f('D19','IF(AND(B11>0,D3>0),(B19*B17-D17)/B11,"")',(295*m-mo)/200)
row(20,['电池新中心 mm',None,'翼展 mm',1200,'检查电池长度、舱壁、线缆和固定带，超出空间需改布局。'],s)
f('B20','IF(ISNUMBER(D19),C11+D19,"")',185+(295*m-mo)/200);sh.write('D20',1200,inp)
row(21,['主翼面积 dm²',None,'翼载 g/dm²',None,'面积按矩形投影计算。翼载无法单独判定失速速度。'],s)
f('B21','D20*D3/10000',26.4);f('D21','IF(B21>0,B17/B21,"")',m/26.4)
bar(22,'实测方法    /    装齐全部飞行部件，断开动力，固定好电池。用平衡架检查纵向重心，并检查左右平衡。',u)
bar(23,'试算不会验证可飞性。重心或结构不确定时先停止试飞。修改布局脚本后，需要手动同步主翼参数、重心比例和重量。')
sh.data_validation('B5:B16',{'validate':'decimal','criteria':'>=','value':0})
sh.data_validation('B18',{'validate':'decimal','criteria':'between','minimum':0,'maximum':1})
page('验证计划','检查    /    父子分工与放飞检查','逐项复核。蓝格可选状态或填写记录。任何异常都先停下处理，孩子远离螺旋桨及通电调试区域。',[15,24,67,15,26],18)
row(4,['阶段','谁来做','检查内容','状态','实测或待办'])
for i,(a,b,c) in enumerate([
('训练','爸爸和教练','在模拟器练迎面修正、复飞和降落，安排教练带飞成熟机。'),
('布局','孩子和爸爸','在纸板侧视图上标电池、机翼和重心。用秤验证重量估计。'),
('气动','爸爸和教练','定翼型、安装角、尾翼与舵量，核算中性点和静稳定裕度。'),
('结构','爸爸','按设计载荷核验翼梁、翼根接头、铰链、舵机和电池固定。'),
('电控','爸爸拆桨操作','逐舵检查方向、回中、最大行程和无卡阻。全舵同时动作检查供电。'),
('教练','两名成人拆桨测试','只移交副翼和升降。主控保留油门，验证松开教练开关能立即接管。'),
('失联','爸爸拆桨操作','分别验证学员链路中断和主链路失联。确认主链路失联停桨设置。'),
('动力','有经验成人','固定台架并清场，按厂家流程实测电流、推力、振动和温升。'),
('配平','爸爸和教练','断电检查飞行全重、重心、横向平衡、桨尖离地间隙及紧固件。'),
('场地','爸爸和教练','确认当地规则、场地许可、净空、天气和隔离区，按说明书测距。'),
('首飞','有经验的试飞员','在合规场地由试飞员单独完成首飞和配平。异常立即中止。'),
('学飞','教练和孩子','默认孩子用模拟器。核清分类、适龄规则、保险与场地要求且获准后，再评估实机。'),
('复盘','孩子和爸爸','断电后检查裂纹、松动及异常发热，记录观察结果，每次只改一项。')],5):
 row(i,[a,b,c,'待检查',''],v);sh.set_row(i-1,33);sh.write(f'D{i}','待检查',num(True,'General'));sh.write_blank(f'E{i}',None,num(True,'General'))
sh.data_validation('D5:D17',{'validate':'list','source':['待检查','已复核','需整改']})
bar(18,'这张表只覆盖项目关键检查点。还要遵循厂商说明、教练判断和场地规则。',u)
page('试验日志','记录    /    每次只改一项','记录原型版本、操作者、实测数据和异常。重心从机头基准向后量。发生异常后先修复并复查，不用次数代替教练判断。',[12,20,13,14,23,32,37],18)
row(4,['日期','版本 / 操作者','总重 g','重心 mm','环境 / 飞行时长','本次改变与实测','结果与下一步'])
for i in range(5,18):
 sh.set_row(i-1,38)
 for j in range(7):cell(i,j,None,inp if j in [2,3] else form)
bar(18,'每次落地先确认动力断开，再检查桨、铰链、接头和电池。每次更换电池或改装后重新检查配平。',u)
page('南京询问单','南京    /    第一个周末先确认场地与教练','当前尚未核实同时提供固定翼双控、7 岁体验和自制机首飞的南京场地。以下是咨询渠道，不是放飞点。',[20,35,47,43],17)
row(3,['顺序','找谁','要问什么','记录回复、日期或工单'])
for i,(a,b,c) in enumerate([
('01  先问场地','南京 12345\n请求转市体育部门或相关主管单位','请提供南京目前可开展遥控固定翼模型活动的航空飞行营地、运营方和公开电话。如何核对空域和当日限制？'),
('02  亲子转介','南京科技馆游客咨询\n025-58076111','能否推荐面向小学低年级的遥控固定翼航模社团、模拟飞行课或活动负责人？不是多旋翼航拍培训。'),
('03  营地确认','向运营方核对项目和开放条件','确认指定空域范围、时段、申请流程、教练资质、保险和未成年人规则。开放参观不等于允许试飞。'),
('04  成人先体验','问教练是否提供成熟固定翼教练机','成人零基础，是否提供双控和现场接管？单次费含机、双控、场地和保险吗？天气取消能否改期？'),
('05  自制机另约','自制 FS-01，翼展 1.2 米\n预计全重 920 克','是否接受个人自制机？能否先审查结构和电控，再由有经验试飞员首飞？收哪些资料，如何计费？'),
('06  孩子参与','7 岁，默认模拟训练和观摩','核对适用类别、年龄要求、活动规则与承保范围。请给出依据。成人在场和双控本身不能证明允许实飞。'),
('07  确认采购','向教练确认两台遥控器版本','记录主控、学员控、教练接口、线材和接收协议。先借用或租用，待实测确认再买。')],4):
 sh.set_row(i-1,46);cell(i,0,a,sub);cell(i,1,b);cell(i,2,c);cell(i,3,None,form)
bar(11,'周末备选    /    若暂未找到营地，继续纸板布局、涂装和室内模拟。公园、河滩、空地或普通航拍地图的可飞标识均不能替代营地空域确认。',u,30)
bar(12,'依据    /    《无人驾驶航空器飞行管理暂行条例》第三十六条规定模型航空器原则上应在为航空飞行营地划定的空域内飞行，国家另有规定的情形除外。',s,30)
bar(13,'分类    /    记录是否带定高、定点等功能。不要仅凭 920 克判断机型、年龄或手续。若更换飞控，重新向主管部门核实。',s,28)
for i,(title,url) in enumerate([('中国政府网  /  无人驾驶航空器飞行管理暂行条例','https://www.gov.cn/zhengce/content/202306/content_6888799.htm'),('体育总局航管中心  /  航空飞行营地公告','https://www.sport.gov.cn/hgzx/n14836/index.html'),('南京科技馆官网  /  游客咨询电话见页尾','https://www.njstm.org.cn/')],14):
 sh.merge_range(i-1,0,i-1,3,'',v);sh.write_url(i-1,0,url,form,title+'    ↗')
bar(17,'核验结果请留在蓝格中。首飞当天再向营地复核临时管制、人员安排和天气。费用按实际报价录入采购页，避免重复下单。',s)
w.close()
