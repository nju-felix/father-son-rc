'use strict';
const $=id=>document.getElementById(id)
const pages=Array.from(document.querySelectorAll('.page'))
$('nav').onchange=()=>{const id=$('nav').value;location.hash=id;$(id).scrollIntoView()}
function nav(){
  for(const t of pages.slice().reverse())if(t.getBoundingClientRect().top<=115){$('nav').value=t.id;break}
}
window.addEventListener('scroll',nav,{passive:true})
nav()
for(const id of ['pull','right']){
  for(const [value,name] of Object.entries({empty:'还未观察',UU:'左上，右上',DD:'左下，右下',UD:'左上，右下',DU:'左下，右上',bad:'不动、仅一边动、异常或看不清'})){
    $(id).add(new Option(name,value))
  }
}
function decide(){
  let a=$('pull').value,b=$('right').value,map=$('mapping').value
  if([a,b].includes('bad'))return '不要改正逆转。松杆并断电，先检查连接和机械卡滞，见第 13 页。'
  if([a,b].includes('empty'))return '先把后拉与右打分开观察。两次都要从中位开始。'
  if(map==='other')return '本判断只支持接收机直连两只舵机。先核实中间设备或接线，不要对调通道。'
  if(a==='UU'&&b==='DU')return '后拉与右打方向符合。保持原设置，再确认前推两边都下、左打左上右下。四向通过后去第 9 页。'
  const same=x=>x==='UU'||x==='DD'
  if(same(a)===same(b))return '组合不符合普通飞翼混控。先核对第 3、5 页的模型、独立接线和混控。不要试改通道方向。'
  if(!map)return '请先断电，沿着两根线核对通道。不要根据上一版图纸猜哪一边接哪一路。'
  if(a==='UU')return '升降正确，右打方向反了。先验证前推和左打。若仅滚转反，按第 8 页下半段断电脱开拉杆、互换两路，先空载复测再更新记录。不要只反转一侧。'
  if(a==='DD')return '两侧升降都反。核实前推也正好相反，核实接线。按第 8 页断电后分别切换 1、2 的输出方向。回到第 6 页从头检查，不碰通道 3。'
  const r=a==='UD',ch=map[r?0:1]
  return '后拉时，'+(r?'右':'左')+'舵面向下。按你核对的接线，先只切换通道 '+ch+' 当前的正／反状态。参照第 8 页，飞机先断电。改后重新测四向，若不符合预期就恢复。'
}
function advice(){$('advice').textContent=decide()}
$('diagnosis').onchange=advice
$('clearObs').onclick=()=>{for(const t of $('diagnosis').querySelectorAll('select'))t.selectedIndex=0;advice()}
advice()
const moves={
 zero:[0,0,0,0,'右杆松手，两个后缘都回到各自原来的位置。'],
 pull:[0,1,1,1,'后拉，左右一起上抬。'],
 push:[0,-1,-1,-1,'前推，左右一起下压。'],
 left:[-1,0,1,-1,'左打，左边抬起，右边压下。'],
 right:[1,0,-1,1,'右打，左边压下，右边抬起。']
}
function move(name){
 const [x,y,l,r,hint]=moves[name]
 $('stick').style.transform='translate('+x*40+'px,'+y*40+'px)'
 for(const [side,val] of [['moveLeft',l],['moveRight',r]]){
   const g=$(side)
   g.style.transform='translateY('+(-val*34)+'px)'
   g.querySelector('rect').style.fill=val>0?'#007067':val<0?'#af4812':'#35576c'
   g.querySelector('text').textContent=val>0?'↑ 上':val<0?'↓ 下':'中位'
   g.querySelector('text').setAttribute('y',val<0?'62':'61')
 }
 $('motionMsg').textContent=hint
 for(const btn of $('motionBtns').children)btn.setAttribute('aria-pressed',btn.dataset.move===name)
}
$('motionBtns').onclick=e=>{if(e.target.dataset.move)move(e.target.dataset.move)}
move('zero')
let step=-1,rev=[false,false],saved=[false,false]
function practice(action){
 let reason=''
 if(action==='reset'){step=-1;rev=[false,false];saved=[false,false]}
 if(action==='ok')step=step<0?0:(step+1)%6
 if(action==='up'||action==='down'){
   if(step>1)reason='练习中只允许修改 1 和 2。短按确认继续换列，或重练。'
   else if(step>=0)rev[step]=!rev[step]
   else reason='你还在列表里。请先短按确认进入。'
 }
 if(action==='save'&&step>=0){
   saved=rev.slice();step=-1
   reason='模拟保存成功。短按确认重新查看。'
 }
 let screen
 if(step===-1){
   screen='<div>功能设置　·　演示</div><div class="sel">▶ 正逆转</div><div>　最大舵量</div><div>　舵机显示</div>'
   if(!reason)reason='现在是功能列表。试着短按确认，看看画面怎么变。'
 }else{
   const row=(label,render)=>'<div class="channels"><span>'+label+'</span>'+Array.from({length:6},(_,i)=>'<span class="'+(i===step?'sel':'')+'">'+render(i)+'</span>').join('')+'</div>'
   screen='<div>正逆转　·　演示</div>'+row('通道',i=>i+1)+row('正向',i=>i>1?'–':rev[i]?'□':'■')+row('反向',i=>i>1?'–':rev[i]?'■':'□')
   if(!reason)reason='已进入通道页。当前选中 '+(step+1)+'。'+(step<2?'上／下键切换本列的正反。':'实机不要改这列。')+'短按确认换列，长按取消保存。'
 }
 $('demo').innerHTML='<div class="screen">'+screen+'</div><label>模拟存档　1 '+(saved[0]?'反':'正')+'　2 '+(saved[1]?'反':'正')+'</label>'
 $('keyresult').textContent=reason
}
$('keypad').onclick=e=>{if(e.target.dataset.key)practice(e.target.dataset.key)}
practice('reset')
const fields=Array.from(document.querySelectorAll('[data-log]')),memoryKey='DD01.fsi6x.cn.v1'
const fmt=x=>x===null?'–':(x>0?'+':'')+Number(x.toFixed(2))
function compute(){
 const vals=Array.from({length:6},(_,k)=>['左','右'].map(s=>document.querySelector('[data-ht="'+k+s+'"]').valueAsNumber))
 const deltas=vals.map(row=>row.map((n,i)=>Number.isFinite(n-vals[0][i])?n-vals[0][i]:null))
 let text=[]
 const test=[[0,0],[1,1],[-1,-1],[1,-1],[-1,1],[0,0]]
 const dist=n=>Number(Math.abs(n).toFixed(2))+' mm'
 deltas.forEach(([l,r],i)=>{
    $('diff'+i).textContent=[fmt(l),fmt(r)].join(' / ')
    if(l===null||r===null||!i)return
    let name=['','后拉','前推','左打','右打','复测'][i]
    if(i===5){text.push('复测回中相差　左 '+fmt(l)+'，右 '+fmt(r)+' mm');return}
    if(Math.sign(l)!==test[i][0]||Math.sign(r)!==test[i][1])text.push(name+'的符号与目标不符，先检查读数与舵向')
    else if(i<3)text.push(name+'左右位移差 '+dist(l-r))
 })
 if([...deltas[3],...deltas[4]].every(x=>x!==null)&&deltas[3][0]>0&&deltas[4][1]>0&&deltas[3][1]<0&&deltas[4][0]<0){
   text.push('两次滚转的上偏差 '+dist(deltas[3][0]-deltas[4][1])+'，下偏差 '+dist(deltas[3][1]-deltas[4][0]))
 }
 $('results').textContent=text.length?text.join('。')+'。只用于机械比较。':'录入中位与动作高度可自动计算位移。上偏为正，下偏为负。'
}
const state=()=>fields.map(x=>x.type==='checkbox'?x.checked:x.value)
function fill(v){fields.forEach((x,i)=>{if(x.type==='checkbox')x.checked=!!v[i];else x.value=v[i]??''});compute()}
function save(){
 compute()
 try{localStorage.setItem(memoryKey,JSON.stringify(state()));$('storage').textContent='只保存在此设备的当前浏览器。换机或清理缓存前请导出。'}
 catch{$('storage').textContent='浏览器未允许本地保存。离开前请导出记录。'}
}
try{fill(JSON.parse(localStorage.getItem(memoryKey)||'[]'))}catch{compute()}
for(const el of fields)el.addEventListener('input',save)
save()
$('clearLog').onclick=()=>{if(confirm('清除本页测量值和所有已核对标记？')){fill([]);save()}}
$('export').onclick=()=>{
 const lines=['DD01 纸燕 840 · 中文 FS-i6X 地面调舵记录','仅作地面检查，不能作为首飞放行。']
 fields.forEach(e=>{lines.push((e.getAttribute('aria-label')||e.parentElement.textContent.trim())+'　'+(e.type==='checkbox'?(e.checked?'已核对':'未核对'):e.value||'未填'))})
 lines.push('后缘读数为 mm，高度向上增加。',$('results').textContent)
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob(['\uFEFF'+lines.join('\r\n')],{type:'text/plain;charset=utf-8'}))
 a.download='DD01-调舵记录.txt';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),60000)
}
