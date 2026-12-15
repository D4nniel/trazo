// Only the masked output canvas is connected to MediaRecorder.
// Source frames and the staging buffer never become downloads or previews of steps.
export function recorder({$,el,button,save,message,view,add,time,drawSteps,dropClip,clearSeed,capacity}){
 const output=$('screen'),ctx=output.getContext('2d',{alpha:false})
 const source=el('video'), stage=el('canvas'),tiny=el('canvas')
 source.playsInline=true;source.muted=true
 tiny.width=40;tiny.height=24
 const frame=stage.getContext('2d',{alpha:false}), probe=tiny.getContext('2d',{willReadFrequently:true})
 let input,track,baseline,encoder,dest,mode='idle',masks=[],draft=null,interval,framer
 let current=0,chunks=[],size=0,start=0,prior=0,previous=null,lastMark=0,abandon=false
 const clips=new Map()
 const elapsed=()=>prior+(mode==='recording'?(performance.now()-start)/1000:0)
 const active=()=>['starting','recording','paused','stopping'].includes(mode)
 const stamp=()=>mode==='recording'?{clip:current,at:elapsed()}:{}
 function update(info){
  const live=active()
  $('noSource').hidden=mode!=='idle'
  output.hidden=mode==='idle'
  $('privacy').hidden=mode!=='ready'
  $('choose').disabled=mode!=='idle'
  $('discard').disabled=['idle','select','stopping'].includes(mode)
  $('detect').disabled=mode!=='idle'&&mode!=='ready'
  $('importBtn').disabled=mode!=='idle'
  $('goCapture').hidden=live
  $('goCapture').textContent=mode==='ready'?'Ver previa':'Preparar captura'
  $('running').hidden=!live
  $('markBar').hidden=mode!=='recording'
  $('pause').textContent=mode==='paused'?'Reanudar':'Pausar'
  $('pause').disabled=!['paused','recording'].includes(mode)
  $('stop').disabled=mode==='stopping'
  $('maskCount').textContent=mode==='idle'?'':masks.length+' MÁSCARAS'
  $('state').textContent=info
  drawSteps()
 }
 function clearSource(){
  clearInterval(interval)
  if(framer&&source.cancelVideoFrameCallback)source.cancelVideoFrameCallback(framer)
  if(track)track.onended=track.onmute=null
  input?.getTracks().forEach(t=>t.stop())
  source.pause();source.srcObject=null
  input=track=null
  dest?.getTracks().forEach(t=>t.stop())
  dest=null
  for(const c of [output,stage,tiny])c.width=c.width
  previous=null;masks=[];draft=null
 }
 function identity(){
  const info=track.getSettings()
  return [source.videoWidth,source.videoHeight,info.width,info.height,info.displaySurface,track.label].join('|')
 }
 function finish(reason,discard=false){
  if(['idle','stopping'].includes(mode))return
  const old=mode
  abandon=discard
  if(old==='recording')prior=elapsed()
  mode='stopping';update(reason)
  if(encoder&&encoder.state!=='inactive'){
   encoder.stop()
  }else{
   mode='idle'
   if(discard&&old==='starting')dropClip(current)
   update(reason)
  }
  clearSource()
  if(!discard)message(reason)
 }
 function mark(){
  probe.drawImage(output,0,0,40,24)
  const pixels=probe.getImageData(0,0,40,24).data
  const t=elapsed()
  if(previous&&t-lastMark>1.6){
   let changed=0
   for(let i=0;i<pixels.length;i+=4)
    if(Math.abs(pixels[i]-previous[i])+Math.abs(pixels[i+1]-previous[i+1])+Math.abs(pixels[i+2]-previous[i+2])>115)changed++
   if(changed>58){
    add('note','',{pending:true,clip:current,at:t})
    lastMark=t
   }
  }
  previous=pixels
 }
 let lastFrame=0,lastProbe=0
 function paint(force=false){
  if(!['ready','recording','paused','starting'].includes(mode))return
  if(!track||track.readyState!=='live'||track.muted||identity()!==baseline){
   finish('Captura detenida. La fuente cambió o dejó de estar disponible. Revisa la toma.')
   return
  }
  if(mode==='paused')return
  if(!force&&performance.now()-lastFrame<60)return
  lastFrame=performance.now()
  frame.drawImage(source,0,0,stage.width,stage.height)
  frame.fillStyle='#121820'
  for(const m of draft?[...masks,draft]:masks){
   frame.fillRect(Math.min(m.x,m.u)-5,Math.min(m.y,m.v)-5,Math.abs(m.u-m.x)+10,Math.abs(m.v-m.y)+10)
  }
  ctx.drawImage(stage,0,0)
  if(mode==='recording'){
   dest.getVideoTracks()[0].requestFrame?.()
   $('timer').textContent=time(elapsed())
   if($('detect').checked&&performance.now()-lastProbe>400){lastProbe=performance.now();mark()}
   if(elapsed()>=900||size>180*1024*1024)finish('Límite de la toma alcanzado. Continúa en otra toma.')
  }
 }
 function tick(){
  paint()
  if(input&&source.requestVideoFrameCallback)framer=source.requestVideoFrameCallback(tick)
 }
 async function choose(){
  if(mode!=='idle')return
  view('record')
  if(!navigator.mediaDevices?.getDisplayMedia||!window.MediaRecorder||!output.captureStream){
   return message('La captura requiere un navegador de escritorio compatible y el servidor local.',true)
  }
  mode='select';update('Selecciona una ventana o pestaña en el navegador.')
  try{
   input=await navigator.mediaDevices.getDisplayMedia({
    video:{frameRate:{ideal:15,max:24}},audio:false,monitorTypeSurfaces:'exclude',
    surfaceSwitching:'exclude',selfBrowserSurface:'exclude',systemAudio:'exclude'
   })
   track=input.getVideoTracks()[0]
   if(!['browser','window'].includes(track.getSettings().displaySurface)){
    finish('Solo se aceptan ventanas o pestañas identificables.',true)
    return
   }
   track.onended=()=>finish('La persona detuvo el uso compartido.')
   track.onmute=()=>finish('La ventana dejó de estar disponible.')
   source.srcObject=input
   await source.play()
   if(!input)return
   // Chrome can renegotiate size during the first few frames.
   // Wait for a steady preview before allowing placement of any mask.
   let last=identity(),steady=0
   for(let i=0;i<40&&steady<7;i++){
    await new Promise(ok=>setTimeout(ok,100))
    if(!input)return
    const now=identity()
    steady=now===last?steady+1:0
    last=now
   }
   if(!source.videoWidth||!source.videoHeight||steady<7)throw Error()
   baseline=identity()
   $('begin').disabled=false
   const k=Math.min(1,1600/source.videoWidth,1000/source.videoHeight)
   output.width=stage.width=Math.floor(source.videoWidth*k/2)*2
   output.height=stage.height=Math.floor(source.videoHeight*k/2)*2
   mode='ready';update('Vista previa. Cubre las áreas sensibles antes de iniciar.')
   paint(true);tick();interval=setInterval(()=>paint(),120)
  }catch{
   clearSource();mode='idle'
   update('Sin captura. Selección cancelada o ventana no disponible.')
  }
 }
 function point(e){
  const b=output.getBoundingClientRect()
  return [Math.round((e.clientX-b.left)*output.width/b.width),Math.round((e.clientY-b.top)*output.height/b.height)]
 }
 output.onpointerdown=e=>{
  if(mode!=='ready')return
  output.setPointerCapture(e.pointerId)
  const [x,y]=point(e)
  draft={x,y,u:x,v:y};$('begin').disabled=true
 }
 output.onpointermove=e=>{if(draft){[draft.u,draft.v]=point(e);paint(true)}}
 output.onpointerup=e=>{
  if(!draft)return
  ;[draft.u,draft.v]=point(e)
  if(Math.abs(draft.x-draft.u)>3&&Math.abs(draft.y-draft.v)>3)masks.push(draft)
  draft=null;paint(true);$('begin').disabled=false;update('Comprueba las zonas cubiertas.')
 }
 output.onpointercancel=()=>{draft=null;$('begin').disabled=false;paint(true)}
 $('maskReset').onclick=()=>{if(mode==='ready'){masks=[];paint(true);update('Máscaras retiradas.')}}
 function storeClip(id,data,imported=false){
  const url=URL.createObjectURL(data)
  const area=el('div'), player=el('video')
  player.controls=true;player.playsInline=true;player.src=url;player.preload='metadata'
  const bar=el('div','bar wrap')
  const remove=()=>{player.pause();player.removeAttribute('src');player.load();URL.revokeObjectURL(url);clips.delete(id);dropClip(id);area.remove()}
  clips.set(id,{player,remove})
  bar.append(el('strong',null,'Toma '+id+(imported?' · Importada':' · Local')),
   button('Anotar aquí',null,()=>{add('note','',{clip:id,at:player.currentTime,pending:true});message('Describe el paso en la secuencia.')}))
  if(!imported)bar.append(button('Guardar WebM',null,()=>{
   if(confirm('¿Revisaste el video completo y confirmas que puedes guardarlo sin revelar información privada?'))save('toma-'+id+'.webm',data)
  }))
  bar.append(button('Descartar',null,()=>{if(confirm('¿Descartar el video? Se mantienen las notas escritas.'))remove()}))
  area.append(player,bar);$('clips').append(area)
 }
 function begin(){
  if(mode!=='ready'||draft)return
  paint(true)
  if(mode!=='ready')return
  current++;chunks=[];size=prior=lastMark=0;previous=null;abandon=false
  const id=current
  try{
   const type=['video/webm;codecs=vp9','video/webm;codecs=vp8','video/webm'].find(t=>MediaRecorder.isTypeSupported(t))
   if(!type)throw Error()
   dest=output.captureStream(15)
   encoder=new MediaRecorder(dest,{mimeType:type,videoBitsPerSecond:1800000})
   encoder.ondataavailable=e=>{if(!abandon&&e.data.size){chunks.push(e.data);size+=e.data.size}}
   encoder.onstop=()=>{
    const ok=!abandon&&size>0
    if(ok)storeClip(id,new Blob(chunks,{type:'video/webm'}))
    else dropClip(id)
    chunks=[];encoder=null;clearSource();mode='idle'
    update(ok?'Toma '+id+' lista para revisar.':'Toma descartada.')
   }
   encoder.onerror=()=>finish('Error de grabación. Toma descartada.',true)
   start=performance.now();encoder.start(750);mode='recording'
   clearSeed()
   $('timer').textContent='00:00'
   update('Grabando la ventana seleccionada. Detén la toma antes de introducir datos privados.')
   paint(true)
  }catch{
   encoder=null;finish('Este navegador no permite grabar WebM.',true)
  }
 }
 $('markStep').onclick=()=>{
  if(mode!=='recording')return
  const row=add('note','',{pending:true})
  if(row){
   lastMark=row.at
   message('Paso marcado en '+time(row.at)+'. Descríbelo al revisar la toma.')
  }
 }
 $('pause').onclick=()=>{
  if(mode==='recording'){
   prior=elapsed();mode='paused';encoder.pause();previous=null;update('En pausa. La imagen está congelada.')
  }else if(mode==='paused'){
   if(identity()!==baseline)return finish('Fuente modificada. Revisa la toma.')
   start=performance.now();encoder.resume();mode='recording';update('Grabando.');paint(true)
  }
 }
 $('stop').onclick=()=>finish('Grabación detenida.')
 $('discard').onclick=()=>{if(!active()||confirm('¿Descartar esta toma?'))finish('Toma descartada.',true)}
 $('choose').onclick=choose
 $('goCapture').onclick=()=>mode==='idle'?choose():view('record')
 $('begin').onclick=begin
 $('importBtn').onclick=()=>$('importVideo').click()
 $('importVideo').onchange=e=>{
  const file=e.target.files[0]
  e.target.value=''
  if(!file)return
  if(!['video/webm','video/mp4'].includes(file.type)||file.size>200*1024*1024)return message('Elige WebM o MP4 de hasta 200 MiB.',true)
  storeClip(++current,file,true)
 }
 const labels={save:'Guardar',save_as:'Guardar como',open:'Abrir',new:'Nuevo',export:'Exportar',import:'Importar',
  print:'Imprimir',preview:'Vista previa',cancel:'Cancelar',close:'Cerrar',next:'Siguiente',back:'Atrás',
  previous:'Anterior',continue:'Continuar',add:'Añadir',undo:'Deshacer',redo:'Rehacer',apply:'Aplicar',
  refresh:'Actualizar',scan:'Escanear',rotate:'Girar',settings:'Configuración',in:'Acercar',out:'Alejar',
  file:'Archivo',edit:'Editar',view:'Ver',ok:'Aceptar',finish:'Finalizar',mix:'Intercalar',copy_pdf:'Guardar copia'}
 $('loadEvents').onclick=()=>$('eventFile').click()
 $('eventFile').onchange=async e=>{
  const f=e.target.files[0]
  e.target.value=''
  if(!f)return
  try{
   if(f.size>32768||active())throw Error()
   const data=JSON.parse(await f.text())
   if(data.version!==1||!Array.isArray(data.events)||!data.events.length||
    data.events.length>Math.min(150,capacity()))throw Error()
   let prior=-1
   for(const x of data.events){
    if(typeof x.code!=='string'||!Object.hasOwn(labels,x.code)||!Number.isSafeInteger(x.ms)||
       x.ms<0||x.ms<prior||x.ms>86400000)throw Error()
    prior=x.ms
   }
   for(const x of data.events)add('control','Activar «'+labels[x.code]+'».',{ms:x.ms,pending:true})
   message('Controles importados. Revisa el contexto de cada acción.')
  }catch{message('Detén la toma y selecciona un JSON válido del complemento con espacio para todos los pasos.',true)}
 }
 window.addEventListener('pagehide',()=>{clearSource();chunks=[];for(const c of clips.values())c.remove()})
 function seek(id,at){
  if(!clips.has(id))return message('Detén la toma antes de reproducirla.')
  view('record')
  const player=clips.get(id).player
  player.scrollIntoView({block:'center'})
  player.currentTime=Math.max(0,at-.65)
  player.play().catch(()=>message('Usa los controles del reproductor.'))
 }
 return {stamp,active,seek}
}
