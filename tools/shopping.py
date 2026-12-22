from pathlib import Path
out = Path(__file__).resolve().parents[1] / 'build'
out.mkdir(exist_ok=True)
import xlsxwriter as x,urllib.parse as p
w=x.Workbook(out / 'FS-NJ-shopping.xlsx')
s=w.add_worksheet('南京到手价');s.hide_gridlines(2);s.freeze_panes(4,2);s.set_landscape();s.fit_to_pages(1,1);s.set_paper(9)
def fmt(bg,fg,size=11):return w.add_format(dict(font_name='Microsoft YaHei',font_size=size,bg_color=bg,font_color=fg,valign='vcenter',align='center',text_wrap=True,border=1,border_color='white'))
h=fmt('#113851','white',14);u=fmt('#08766B','white');a=fmt('#EDF5F4','#163448');b=fmt('#E4F0FF','#0056AB');t=fmt('#FFF1DA','#813809');n=fmt('#D6F5EA','#0D624D')
for i,ww in enumerate([15,26,9,9,10,10,10,10,10,10,10,10,12,14]):s.set_column(i,i,ww)
def bar(i,msg,sty=a):
 s.merge_range(i-1,0,i-1,13,msg,sty);s.set_row(i-1,29)
bar(1,'FS–01   /   南京采购比价     •     300 mm 静态机身样段',h)
bar(2,'单价及运费留空待核。蓝格按同规格填写每包数量、整包价及运费，包邮填 0。相同店铺合并发货时只记一次运费。')
bar(3,'按最少整包数比较。预算栏是自定控制线，非市场报价。点击平台名跳转搜索，跳过广告裱纸板、门窗填缝胶。',t)
s.write_row(3,0,['物品','规格 / 计量单位','需用量','预算元','渠道 A','每包量','包价 A','运费 A','渠道 B','每包量','包价 B','运费 B','较低总价','选择'],u)
items=[
('蒙皮','3 mm × 300 × 450 mm / 张',2,16,'航模 3mm 无纸面 KT板芯 PS泡沫板'),
('隔框','5 mm × 300 × 450 mm / 张',1,10,'航模 5mm 无纸面 KT板芯 PS泡沫板'),
('纵向木条','巴尔沙木 3×3×500 mm / 根',6,12,'巴尔沙木条 3x3x500 轻木条'),
('泡沫专用胶','UHU POR 40g / 支',1,30,'UHU POR 40g 保丽龙胶'),
('打磨砂纸','180、240、320 目各含一张 / 套',1,10,'砂纸 180 240 320 组合'),
('可选 XPS','300×200×50 mm / 块',1,12,'XPS 雕刻泡沫板 30x20x5cm'),
('可选夹板','桦木 2×150×200 mm / 张',1,12,'模型 桦木层板 2mm 150x200'),
('可选美纹纸','低黏 10 mm × 10 m / 卷',1,5,'美纹纸 低粘 10mm 10米')]
for i,(name,sp,q,pr,key) in enumerate(items,5):
 s.set_row(i-1,38);s.write_row(i-1,0,[name,sp,q,pr],a)
 for j,base,store in [(4,'https://s.taobao.com/search?q=','淘宝'),(8,'https://search.jd.com/Search?keyword=','京东')]:
  s.write_url(i-1,j,base+p.quote(key),b,store)
  for k in range(j+1,j+4):s.write_blank(i-1,k,None,b)
 A=f'ROUNDUP(C{i}/F{i},0)*G{i}+H{i}';B=f'ROUNDUP(C{i}/J{i},0)*K{i}+L{i}'
 s.write_formula(f'M{i}',f'=IF(AND(COUNT(F{i}:H{i},J{i}:L{i})=6,F{i}>0,J{i}>0),MIN({A},{B}),"")',n,'')
 s.write_formula(f'N{i}',f'=IF(M{i}="","待核价",IF({A}={B},"同价",IF({A}<{B},"A","B")))',n,'待核价')
for i,end,name in [(13,9,'基础五项'),(14,12,'含全部可选')]:
 s.merge_range(f'A{i}:C{i}',name,u);s.write_formula(f'D{i}',f'=SUM(D5:D{end})',a,sum(z[3] for z in items[:end-4]));s.merge_range(f'E{i}:L{i}','两边均填写后计算。若拆单引发额外运费，请以整单结算为准。',a);s.merge_range(f'M{i}:N{i}','',n);s.write_formula(f'M{i}',f'=IF(COUNT(M5:M{end})={end-4},SUM(M5:M{end}),"待核价")',n,'待核价')
bar(15,'苏宁商品直链   /   已核对商品标题，未核到南京到手价。大板与小样的数量不同，请按实际需要选择。',u)
for i,(name,link,note) in enumerate([('卡夫威尔 YS3238','0000000000/12453570980','10 片装含 180、240、320 目。样件只用其中几张，家有砂纸可跳过。'),('新凯益 240 目单张','0071616934/12442110500','单张补货用，不能按全套比较。'),('盛京联硕 XPS 50 mm','0071616809/12442782568','1200×600×50 mm 大板，按面积相当于 12 块小样。标题和重量信息存疑，确认材质、运费后再买。'),('中锦科技 XPS 50 mm','0071616820/12442349790','同尺寸但详情材质写橡胶。未获卖家确认前不建议购买。')],16):
 s.merge_range(f'A{i}:B{i}','',b);s.write_url(f'A{i}','https://product.suning.com/'+link+'.html',b,name);s.merge_range(f'C{i}:N{i}',note,a);s.set_row(i-1,28)
bar(20,'仅用于工艺样件。与孩子制作时，成人负责切割、打磨和通风用胶，先在边角料试粘。结构承力件另行选材验证。',t)
w.close()
