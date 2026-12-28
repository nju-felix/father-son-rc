// Coordinates in mm, in GLB order (aft, up, left). Labels are screen projections.
const iso=[-.92,.91,1.24], low=[-.46,-1,.8], top=[0,1,0], bt=[0,-1,0], side=[0,.08,1], back=[1,.24,0]
const V=(center,dir,w,h,parts,marks,up)=>({center,dir,w,h,parts,marks,up})
const wing='A T0 TL TR',elev='EL ER tapeL tapeR', hull='SL SR PL PR P0',belly='B0 B1 GL GR skid',rod='RB RT YL YR UL UR VL VR JL JR QL QR'
const leads='wire_leadL wire_leadR', servos='servoL servoR wrapL wrapR',bat='BAT hook loop0 loop1',esc='ESC heat0 heat1 heat2 heat3 heat4 heat5 XT60',rx='RX pin0 pin1 pin2 pin3 pin4 pin5'
const motor='P0 can mount head', closed='H C tab0 tab1 rear hinge'
const allWing=wing+' '+elev+' FL FR K',tow=wing+' '+rod, nose=hull+' '+motor+' '+rod+' A'
const open=nose+' '+esc+' '+rx+' '+bat+' wire_control wire_phase wire_power '+leads
const stations=[['X0 · 翼鼻',0,0,0],['X326 · 主杆',326,4,195],['X464 · 铰线',464,3,-195]]
const under=[['U · 前承座',24,-5,18],['J · 后垫块',317,-5,-301],['RB · 652',326,-5,80]]
const coords=[['47 电池 · X129',129,31,2],['接收机 · X270',270,18,-2]]
export const views={
 full:V([257,38,0],iso,965,690,'*',[['05 前防火墙',-3,18,16],['26 左翼尖',428,66,420],['29 左升降副翼',490,3,205]]),
 top:V([265,0,0],top,940,644,allWing+' RT',stations,[-1,0,0]),
 paint:V([265,38,0],iso,945,670,allWing+' '+hull+' '+servos+' RT H C',[['舱底留白',137,50,0],['舵机底留白',351,12,223.5]]),
 bed:V([54,-3,31],low,190,138,'A UL UR YL YR',[['U · 木贴翼',28,-5,17],['斜杆贴翼',78,-4,55]]),
 joint:V([314,-7,301],[-.55,-1,.72],138,98,'A RB JL YL QL',[['21 QL · 跨三处',319,-8,305],['17 YL · 斜杆',292,-5,282],['24 RB · 下横杆',326,-5,266]]),
 wood:V([173,-4,0],[0,-1,0],745,439,'P0 UL UR VL VR PL PR JL JR QL QR',[['05 P0 · 1 片',0,15,0],['QL · 左后盖',318,-8,307],['QR · 右后盖',318,-8,-307]],[-1,0,0]),
 rods:V([186,0,0],bt,744,425,'A '+rod, [['斜杆起点 X45',45,-5,20],['终点 X313',313,-4,-304],['横杆 X326',326,-5,94]],[-1,0,0]),
 front:V([8,14,0],[-1,-.44,.54],133,106,'A P0 PL PR UL UR YL YR VL VR',[['P0 · 50 方板',-3,37,-8],['V · 下盖片',28,-8.5,14]]),
 motor:V([13,18,0],[-.52,.75,1],164,116,motor+' A PL PR '+esc+' wire_phase',[['01 固定端锁架',-17,35,0],['49 电调 · X8 起',41,18,1]]),
 tail:V([480,0,0],top,920,190,wing+' '+elev,[['T0 · 136',504,3,0],['左舵 · 309',486,3,232],['右舵 · 309',486,3,-232]],[-1,0,0]),
 bottom:V([260,0,0],bt,950,620,tow+' '+elev,under,[-1,0,0]),
 bar:V([326,0,0],top,725,240,wing+' RT '+leads,[['上横杆 X326',326,4,0],['软套跨杆',326,6,200]],[-1,0,0]),
 strap:V([131,-21,0],[1,.19,.30],210,145,'B0 B1 GL GR '+bat,[['双带绕腹脊 · 试位',166,-44,12],['上方收紧',120,32,0]]),
 belly:V([161,-24,0],[.28,-.57,1],400,230,'A UL UR VL VR YL YR RB B0 GL GR',[['34 腹脊',109,-58,1],['35 左补片',68,-18,7],['RB · X326',326,-4,46]]),
 skid:V([118,-51,0],[-.42,-.57,1],322,185,'A '+belly,[['B1 · 从 X6 起',19,-74,11],['两层纤维带',178,-76,2]]),
 wall:V([256,19,0],[.28,.68,1],226,154,'A SL SR '+leads+' '+rx,[['过壁试位 X280',280,17,29],['插针朝前',232,10,-6]]),
 fin:V([426,17,0],[.94,.44,1.6],887,426,allWing,[['K · 中线',488,48,0],['FL · 直立',475,64,420],['FR · 直立',423,39,-420]]),
 electric:V([155,14,0],top,377,135,open,coords,[0,0,-1]),
 battery:V([136,13,0],[-.25,1,.6],237,152,'A '+bat+' '+esc+' wire_power',[['X120 前带',120,32,1],['X166 后带',166,32,1],['XT60 留松弯',90,43,-9]]),
 servo:V([349,12,222],[.38,.69,1],129,88,'A RT servoL wrapL wire_leadL',[['51 直贴翼顶',352,20,222],['跨带避开输出轴',346,25,223]]),
 wires:V([287,0,0],top,516,204,'A RT '+servos+' '+leads+' '+rx+' SL SR wire_control',[['CH2 左',351,20,223.5],['CH1 右',351,20,-223.5],['CH3 电调线',224,12,8]],[-1,0,0]),
 radio:V([246,11,0],[-.56,.85,.55],132,81,'A '+rx+' '+leads+' wire_control',[['50 接收机',274,18,3],['三芯按列接',231,11,-3]]),
 link:V([418,11,223],[.04,.37,1],205,93,'A EL RT servoL wrapL armL hornL backL linkL tapeL wire_leadL',[['53 摆臂',357,28,232],['55 舵角',475,16,223],['X464 铰线',464,3,247]]),
 lid:V([153,24,0],[.18,1,-.79],391,188,'A '+hull+' '+closed,[['左侧连续带',144,51,26],['X60',60,51,-26],['X230',230,51,-26],['可揭斜盖',292,32,-15]]),
 rearView:V([395,9,0],back,970,288,'*',[['左 EL',521,3,240],['右 ER',521,3,-240]]),
 cg:V([250,0,0],top,660,500,open+' '+allWing+' '+servos,[['电池中心 129',129,32,0],['重心试位 186.9',186.9,3,123]], [0,0,-1]),
 side:V([141,0,0],[0,0,1],445,236,'*',[['纸盘 Ø152.4',-42,-53,0],['耐磨面',106,-76,0]])
}
