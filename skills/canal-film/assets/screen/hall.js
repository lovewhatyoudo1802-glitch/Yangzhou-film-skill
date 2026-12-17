'use strict'
const $=q=>document.querySelector(q), all=q=>[...document.querySelectorAll(q)]
const films=all('#screen video'),choices=all('.voice'),sceneBtn=all('.scene'),subtitles=@CATALOGUE,segments=@MARKS
const box=$('#screen'),scrub=$('#scrub'),curtain=$('#curtain'),hint=$('#hint'),notes=$('#notes'),gallery=$('#gallery')
const total=1020, fps=25, lengthSec=total/fps, clamp=(n,a,b)=>Math.max(a,Math.min(b,n))
const stamp=n=>'00:'+clamp(n,0,lengthSec).toFixed(2).padStart(5,'0')
const sceneAt=(idx,f)=>idx.findLastIndex(k=>f>=k[0])
const title=['B〈撥水〉','C〈追月〉']
let current=0,intended=false,speed=1,silent=false,ended=false,pair=false,paired=false,drag=false,goBack=false
let lastClock=-1,nowEntry=-1,nowPart=-1,hideTimer,tipTimer,unique=0,bookReady=false
const film=()=>films[current],at=()=>film().currentTime
function ico(q,k,label){
 const b=$(q)
 b.querySelector('use').setAttribute('href','#'+k)
 b.setAttribute('aria-label',label)
}
function message(t){
 hint.textContent=t;hint.classList.add('show')
 clearTimeout(tipTimer)
 tipTimer=setTimeout(()=>hint.classList.remove('show'),950)
}
function awake(){
 clearTimeout(hideTimer)
 box.classList.remove('dim')
 if(intended&&!drag)hideTimer=setTimeout(()=>{if(intended&&!drag&&!film().paused)box.classList.add('dim')},1660)
}
function buttons(){
 choices.forEach(b=>b.setAttribute('aria-pressed',+b.dataset.track===current?'true':'false'))
 $('#both').setAttribute('aria-pressed',pair?'true':'false')
 $('#both span').textContent=pair?(paired?'第二曲播放中':'連放　'+(current?'C → B':'B → C')):'兩曲連放'
 $('.direct').href=film().getAttribute('src')
 ico('#go',intended?'pause':ended?'replay':'play',intended?'暫停':ended?'從頭播放':'播放')
 ico('#volume',silent?'mute':'sound',silent?'開啟聲音':'靜音')
 $('#rate').textContent=speed+'×'
}
function paint(time,force=false){
 const f=Math.min(total-1,Math.max(0,Math.floor(fps*time+.00005)))
 const units=ended?total:f
 if(units===lastClock&&!force)return
 lastClock=units
 const ratio=clamp(time/lengthSec,0,1)*100+'%'
 if(!drag)scrub.value=units
 $('#played').style.width=ratio;$('#bead').style.left=ratio
 $('#clock').textContent=stamp(ended?lengthSec:f/fps)
 scrub.setAttribute('aria-valuetext',stamp(ended?lengthSec:f/fps))
 const next=sceneAt(subtitles,f)
 if((next!==nowEntry||force)&&curtain.hidden){
     nowEntry=next
     $('#place').textContent=subtitles[next][2]
     $('#context').textContent=subtitles[next][3]
 }
 const k=sceneAt(segments,f)
 if(k!==nowPart||force){
     nowPart=k
     sceneBtn.forEach((b,i)=>i===k&&curtain.hidden?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current'))
 }
}
function watch(){
 if(intended&&!film().seeking&&!drag&&!ended)paint(at())
 requestAnimationFrame(watch)
}
function play(value){
 intended=value
 const v=film()
 if(value){
   if(!curtain.hidden)curtain.hidden=true
   if(ended||at()>=lengthSec-.004){ended=false;v.currentTime=0}
   v.playbackRate=speed;v.muted=silent
   const promise=v.play()
   if(promise)promise.catch(err=>{
      if(film()!==v||err.name==='AbortError'||!intended)return
      intended=false;buttons();awake()
      if(err.name==='NotAllowedError')message('按播放鍵繼續')
      else $('#fault').hidden=false
   })
   paint(v.currentTime,true)
 }else v.pause()
 buttons();awake()
}
function selected(k,pos,resume=false,instant=false){
 const was=current,rev=++unique
 current=k
 films.forEach((v,j)=>{if(j!==k)v.pause()})
 const t=clamp(pos,0,lengthSec-.001),v=film()
 $('#fault').hidden=true
 v.muted=silent;v.playbackRate=speed
 const ready=()=>{
   if(v!==film()||rev!==unique)return
   if(Math.abs(v.currentTime-t)>.0003)v.currentTime=t
   if(!v.seeking&&v.readyState>=2)reveal(v)
 }
 if(v.readyState>0)ready()
 else {v.preload='auto';v.addEventListener('loadedmetadata',ready,{once:true})}
 if(resume||instant||pos>0)curtain.hidden=true
 paint(t,true)
 play(resume)
 if(instant&&resume&&t<.005&&!drag){
   clearTimeout(hideTimer)
   box.classList.add('dim')
 }
 if(k!==was&&!instant&&curtain.hidden)message(title[k])
}
function reveal(v){
 if(film()!==v||v.seeking)return
 films.forEach(x=>x.classList.toggle('live',x===v))
 paint(ended?lengthSec:at(),true)
}
function pick(k){
 if(k===current)return
 paired=false
 selected(k,ended?lengthSec-.02:at(),intended)
}
function toggle(){
 if(ended) {paired=false;ended=false;selected(current,0,true,true)}
 else if(!intended&&!curtain.hidden)selected(current,0,true,true)
 else play(!intended)
}
function move(pos,resume=intended){
 ended=false;curtain.hidden=true
 selected(current,clamp(pos,0,lengthSec-.001),resume,true)
}
function precise(n){move((clamp(n,0,1019)+.09)/fps,false)}
function rate(){
 speed=speed===1?.5:speed===.5?.25:1
 films.forEach(x=>x.playbackRate=speed)
 buttons();awake()
}
function volume(){silent=!silent;films.forEach(v=>v.muted=silent);buttons();awake()}
async function expand(){
 try{
   if(document.fullscreenElement)await document.exitFullscreen()
   else if(box.requestFullscreen)await box.requestFullscreen()
   else if(film().webkitEnterFullscreen)film().webkitEnterFullscreen()
   else message('本機可按 F11 放大瀏覽器')
 }catch{message('瀏覽器未開啟全螢幕')}
}
function dialogBox(d){
 play(false)
 if(!d.open)d.showModal()
}
function browse(){
 if(!bookReady){
   const frag=document.createDocumentFragment()
   for(const [i,[a,f,note,desc,image]] of subtitles.entries()){
      const el=document.createElement('button')
      el.className='entry'
      el.innerHTML='<img src="'+image+'" alt=""><time>'+stamp(f/fps)+'</time><b></b><span></span>'
      el.querySelector('b').textContent=note;el.querySelector('span').textContent=desc
      el.onclick=()=>{gallery.close();precise(f)}
      frag.appendChild(el)
   }
   $('#entries').appendChild(frag)
   bookReady=true
 }
 const mark=sceneAt(subtitles,Math.floor(at()*fps))
 const entries=all('.entry')
 entries.forEach((b,i)=>i===mark?b.setAttribute('aria-current','true'):b.removeAttribute('aria-current'))
 dialogBox(gallery)
 if(mark<4)gallery.scrollTop=0
 else entries[mark].scrollIntoView({block:'center',behavior:'instant'})
}
for(const v of films){
 for(const e of ['seeked','loadeddata','canplay','playing'])v.addEventListener(e,()=>reveal(v))
 v.addEventListener('play',()=>{if(film()!==v||!intended)v.pause()})
 v.addEventListener('error',()=>{if(v===film()){$('#fault').hidden=false;play(false)}})
 v.addEventListener('ended',()=>{
   if(film()!==v||at()<lengthSec-.05||!intended)return
   if(pair&&!paired){
      paired=true;ended=false;selected(1-current,0,true,true)
      return
   }
   ended=true;paired=false;pair=false;play(false);paint(lengthSec,true)
 })
}
$('#curtain').onclick=toggle
$('#glass').onclick=()=>{if(box.classList.contains('dim')&&matchMedia('(pointer:coarse)').matches)awake();else toggle()}
$('#glass').ondblclick=expand
$('#go').onclick=toggle
$('#both').onclick=()=>{pair=!pair;paired=false;buttons();if(pair&&!intended)toggle()}
$('#full').onclick=expand;$('#volume').onclick=volume;$('#rate').onclick=rate
$('#notesOpen').onclick=()=>dialogBox(notes)
$('#galleryOpen').onclick=$('#cue').onclick=browse
sceneBtn.forEach((el,k)=>el.onclick=()=>move(segments[k][0]/fps,true))
choices.forEach(el=>el.onclick=()=>pick(+el.dataset.track))
for(const d of [gallery,notes]){
 d.querySelector('.close').onclick=()=>d.close()
 d.onclick=e=>{
   if(e.target!==d)return
   const r=d.getBoundingClientRect()
   if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close()
 }
}
box.addEventListener('pointermove',e=>{if(e.pointerType!=='touch')awake()})
box.addEventListener('focusin',awake)
document.addEventListener('fullscreenchange',()=>{
 const full=!!document.fullscreenElement
 ico('#full',full?'shrink':'expand',full?'退出全螢幕':'全螢幕')
 awake()
})
for(let i=1;i<segments.length;i++){
 const tick=document.createElement('i')
 tick.style.left=segments[i][0]/total*100+'%'
 $('#ticks').appendChild(tick)
}
function pointerPreview(e){
 const b=scrub.getBoundingClientRect(),r=clamp((e.clientX-b.left)/b.width,0,1),s=$('#preview')
 s.textContent=stamp(r*lengthSec)+'　'+segments[sceneAt(segments,r*total)][1]
 s.classList.add('show')
 s.style.left=clamp(r*b.width,s.offsetWidth/2,b.width-s.offsetWidth/2)+'px'
}
scrub.onpointerdown=e=>{
 goBack=intended;drag=true;play(false)
 try{scrub.setPointerCapture(e.pointerId)}catch{}
 pointerPreview(e)
}
scrub.oninput=()=>move(+scrub.value/fps,drag?false:intended)
scrub.onpointermove=pointerPreview
scrub.onpointerleave=()=>$('#preview').classList.remove('show')
function up(){
 if(!drag)return
 const t=+scrub.value/fps
 drag=false
 move(t,goBack&&t<lengthSec-.004)
 $('#preview').classList.remove('show')
}
window.addEventListener('pointerup',up)
window.addEventListener('pointercancel',up)
window.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||gallery.open||notes.open)return
 if(e.target===scrub&&(e.key==='ArrowLeft'||e.key==='ArrowRight'))return
 if(e.key==='Enter'&&e.target.closest('button,a,input,summary'))return
 let key=e.key.toLowerCase()
 if(key===' '||key==='k'||key==='enter')toggle()
 else if(key==='b'||key==='1')pick(0)
 else if(key==='c'||key==='2')pick(1)
 else if(key==='m')volume()
 else if(key==='r')rate()
 else if(key==='f')expand()
 else if(key==='g'&&!document.fullscreenElement)browse()
 else if(key==='home')move(0)
 else if(key==='end')precise(total-1)
 else if(key==='arrowleft'||key==='arrowright')move(at()+(key==='arrowleft'?-3:3))
 else if(e.code==='Comma'||e.code==='Period')precise(Math.floor(at()*fps+.0002)+(e.code==='Comma'?-1:1))
 else return
 e.preventDefault()
})
document.addEventListener('visibilitychange',()=>{if(document.hidden&&intended)play(false)})
films[0].classList.add('live')
paint(0,true);buttons();watch()
