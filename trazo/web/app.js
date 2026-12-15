import {recorder} from './capture.js'
import {utilities} from './extras.js'

const $ = id => document.getElementById(id)
const paths = {
 copy:'M9 4h10v14H9z M5 7H3v14h11v-1',screen:'M3 4h18v13H3z M12 17v4 M8 21h8',
 grid:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 lock:'M6 10h12v11H6z M8 10V7a4 4 0 0 1 8 0v3 M12 14v3',
 mix:'M3 6h3c6 0 6 12 12 12h3 M17 14l4 4-4 4 M3 18h3l3-3 M15 8l3-2h3 M17 2l4 4-4 4',
 spark:'M12 2l2 8 8 2-8 2-2 8-2-8-8-2 8-2z M4 3v4 M2 5h4',
 download:'M12 3v12 M7 10l5 5 5-5 M4 15v5h16v-5',upload:'M12 16V3 M7 8l5-5 5 5 M4 15v5h16v-5',
 arrow:'M4 12h16 M14 6l6 6-6 6',undo:'M3 10h12a6 6 0 0 1 0 12h-5 M9 4l-6 6 6 6',
 left:'M15 6l-6 6 6 6',right:'M9 6l6 6-6 6',down:'M6 9l6 6 6-6',up:'M6 15l6-6 6 6',
 rotate:'M21 11a9 9 0 1 0-1 6 M21 4v7h-7',
 trash:'M4 6h16 M9 6V3h6v3 M6 6l1 15h10l1-15 M10 10v7 M14 10v7',
 code:'M7 6l-6 6 6 6 M17 6l6 6-6 6 M14 4l-4 16',
 x:'M5 5l14 14 M5 19L19 5', plus:'M5 12h14 M12 5v14',play:'M6 4l14 8-14 8z'
}
function el(tag,cls,text) {
 const n=document.createElement(tag)
 if(cls)n.className=cls
 if(text!=null)n.textContent=text
 return n
}
function icon(container,name){
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg')
 const path=document.createElementNS(svg.namespaceURI,'path')
 path.setAttribute('d',paths[name])
 for(const [k,v] of Object.entries({viewBox:'0 0 24 24',fill:'none',stroke:'currentColor','stroke-width':'1.85','stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true'}))svg.setAttribute(k,v)
 svg.append(path)
 container.append(svg)
}
document.querySelectorAll('[data-i]').forEach(x=>icon(x,x.dataset.i))
function button(label,name,click,disabled=false){
 const b=el('button')
 b.title=label
 b.setAttribute('aria-label',label)
 b.type='button'
 if(name)icon(b,name)
 else b.textContent=label
 b.disabled=disabled
 b.onclick=click
 return b
}
let timeout
function message(text,err=false){
 $('message').textContent=text
 $('message').hidden=false
 $('message').className=err?'error':''
 clearTimeout(timeout)
 timeout=setTimeout(()=>$('message').hidden=true,5000)
}
async function api(op,body){
 const r=await fetch('/api/'+op,{method:'POST',headers:{'Content-Type':'application/json',
 'X-Trazo':document.querySelector('meta[name=session]').content},body:JSON.stringify(body)})
 const res=await r.json()
 if(!r.ok)throw Error(res.error)
 return res
}
function blob(encoded,mime){
 const str=atob(encoded),buf=new Uint8Array(str.length)
 for(let i=0;i<str.length;i++)buf[i]=str.charCodeAt(i)
 return new Blob([buf],{type:mime})
}
function save(filename,data){
 const a=el('a')
 a.href=URL.createObjectURL(typeof data==='string'?new Blob([data],{type:'text/markdown;charset=utf-8'}):data)
 a.download=filename
 a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),30000)
}
function pdf64(file) {
 if(!file || file.size>32*1024*1024)throw Error('Elige un PDF de hasta 32 MiB.')
 return new Promise((ok,fail)=>{
  const r=new FileReader()
  r.onload=()=>ok(r.result.split(',')[1])
  r.onerror=()=>fail(Error('No se pudo leer el PDF.'))
  r.readAsDataURL(file)
 })
}
function view(name){
 for(const b of document.querySelectorAll('nav button')){
  const active=b.dataset.view===name
  $(b.dataset.view).hidden=!active
  if(active)b.setAttribute('aria-current','page')
  else b.removeAttribute('aria-current')
 }
 window.scrollTo(0,0)
}
document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>view(b.dataset.view))

const steps=[]
let insertAt=null, capture, manualGoal=false
const time=t=>String(Math.floor(t/60)).padStart(2,'0')+':'+String(Math.floor(t%60)).padStart(2,'0')
function invalidate(){
 $('reviewed').checked=false
 $('downloads').hidden=true
}
function clearSeed(){
 if(steps.length===2&&steps.every(x=>x.seed&&!x.edited&&!x.key)){
  steps.length=0
  insertAt=null
  drawSteps()
 }
}
function add(code,text,extra={}){
 if(code==='note'||code==='control')clearSeed()
 if(steps.length>=200){message('Se alcanzó el máximo de 200 pasos.',true);return}
 const row={code,text,key:'',pending:false,...capture?.stamp(),...extra}
 const target=insertAt===null ? steps.length : steps.indexOf(insertAt)+1
 steps.splice(target,0,row)
 if(insertAt)insertAt=row
 drawSteps()
 return row
}
function drawSteps(){
 invalidate()
 $('amount').textContent=steps.length
 $('build').disabled=!steps.length||capture?.active()
 $('reset').disabled=!steps.length
 $('saveDraft').disabled=!steps.length||capture?.active()
 $('openDraft').disabled=!!capture?.active()
 const box=$('timeline')
 const elFocus=document.activeElement
 const focused=elFocus.closest('.step')
 const oldIndex=focused?Array.from(box.children).indexOf(focused):-1
 const editing=oldIndex>=0&&['TEXTAREA','INPUT'].includes(elFocus.tagName)
 const position=editing?[elFocus.selectionStart,elFocus.selectionEnd]:[]
 box.replaceChildren()
 if(!steps.length)box.append(el('p',null,'Prueba «Intercalar» o añade un paso para empezar.'))
 const place=$('target')
 place.hidden=!insertAt
 if(insertAt)place.replaceChildren('Insertando después del paso '+(steps.indexOf(insertAt)+1)+' ',button('Volver al final',null,()=>{insertAt=null;drawSteps()}))
 steps.forEach((row,i)=>{
  const div=el('div','step'+(row.pending?' pending':''))
  div.append(el('span','num',String(i+1).padStart(2,'0')))
  const tag=el('div','tag',row.pending?'POR REVISAR':row.code==='control'?'WINDOWS':row.code==='note'?'NOTA':'EDITOR PDF')
  if(row.ms!=null)tag.append(el('span',null,'· '+time(row.ms/1000)))
  if(row.clip!=null)tag.append(el('span',null,'· T'+row.clip+' '+time(row.at)))
  const edit=el('textarea')
  edit.value=row.text
  edit.placeholder='Describe el control y el resultado'
  edit.maxLength=360
  edit.setAttribute('aria-label','Paso '+(i+1))
  edit.rows=2
  edit.spellcheck=false
  const resize=()=>{edit.style.height='auto'; edit.style.height=edit.scrollHeight+4+'px'}
  edit.oninput=()=>{row.text=edit.value;row.edited=true;invalidate();resize()}
  const bar=el('div','stepbar')
  const move=d=>{[steps[i],steps[i+d]]=[steps[i+d],steps[i]];drawSteps();box.children[i+d].querySelector('textarea').focus()}
  bar.append(button('Subir paso','up',()=>move(-1),!i),button('Bajar paso','down',()=>move(1),i===steps.length-1),
    button('Insertar después','plus',()=>{insertAt=row;drawSteps();$('note').focus()}),
    button('Eliminar paso','trash',()=>{steps.splice(i,1);if(insertAt===row)insertAt=null;drawSteps()}))
  if(row.clip!=null)bar.append(button('Ver toma','play',()=>capture.seek(row.clip,row.at)))
  if(row.pending){
   const done=button('Revisado',null,()=>{
    if(!row.text.trim())return message('Describe lo observado antes de aprobar.',true)
    row.pending=false;drawSteps()
   })
   done.className='resolve'
   bar.append(done)
  }
  const details=el('details')
  const key=el('input')
  key.setAttribute('aria-label','Teclado del paso '+(i+1))
  key.placeholder='Ej. Tab hasta Guardar e Intro'
  key.maxLength=250; key.value=row.key;key.spellcheck=false
  key.oninput=()=>{row.key=key.value;invalidate()}
  details.append(el('summary',null,'Instrucción de teclado'),key)
  div.append(tag,edit,bar,details)
  box.append(div)
  resize()
  if(editing&&oldIndex===i){
   const field=elFocus.tagName==='INPUT'?key:edit
   if(field===key)details.open=true
   field.focus({preventScroll:true});field.setSelectionRange(...position)
  }
 })
}
$('noteForm').onsubmit=e=>{e.preventDefault();if($('note').value.trim()){add('note',$('note').value.trim());$('note').value=''}}
$('reset').onclick=()=>{
 if(confirm('¿Vaciar los pasos de la secuencia? Las tomas se conservan.')){
  steps.length=0;insertAt=null;drawSteps()
 }
}
$('saveDraft').onclick=async()=>{
 try{
  const raw={schema:'trazo-notes/1',steps:steps.map(({text,key})=>({text,key}))}
  const safe=await api('draft',raw)
  if(confirm('¿Revisaste los textos y atajos para que no contengan información privada? Se guardarán solo esas notas.')){
   save('borrador-trazo.json',new Blob([JSON.stringify(safe,null,2)],{type:'application/json'}))
  }
 }catch(e){message(e.message,true)}
}
$('openDraft').onclick=()=>$('draftFile').click()
$('draftFile').onchange=async e=>{
 const f=e.target.files[0]
 e.target.value=''
 if(!f)return
 try{
  if(f.size>524288)throw Error('El borrador supera el límite de 512 KiB.')
  const data=await api('draft',JSON.parse(await f.text()))
  if(capture.active())throw Error('Detén la grabación antes de añadir notas.')
  const seed=steps.length===2&&steps.every(x=>x.seed&&!x.edited&&!x.key)
  if((seed?0:steps.length)+data.steps.length>200)throw Error('El total superaría 200 pasos. Se conserva la secuencia actual.')
  const pos=seed?0:insertAt?steps.indexOf(insertAt)+1:steps.length
  const into=seed?'en lugar del ejemplo':pos?'después del paso '+pos:'al inicio'
  if(!confirm('¿Añadir '+data.steps.length+' pasos '+into+'? Se marcarán para revisión manual.'))return
  clearSeed()
  const incoming=data.steps.map(x=>({...x,code:'note',pending:true}))
  steps.splice(pos,0,...incoming)
  insertAt=null;drawSteps()
  $('timeline').children[pos].querySelector('textarea').focus()
  message('Borrador añadido. Revisa las notas antes de usarlas.')
 }catch(err){message(err instanceof SyntaxError?'El borrador no es un JSON válido.':err.message,true)}
}
function dropClip(id){
 for(let i=steps.length-1;i>=0;i--)if(steps[i].clip===id){
  if(steps[i].pending&&!steps[i].text){if(insertAt===steps[i])insertAt=null;steps.splice(i,1)}
  else{delete steps[i].clip;delete steps[i].at}
 }
 drawSteps()
}
const shared={$,el,button,api,save,message,blob,view,add,time,drawSteps,dropClip,pdf64,clearSeed,capacity:()=>200-steps.length}
capture=recorder(shared)
utilities(shared)
const files=[null,null],history=[]
let order=[],slot=0,drag=null,busy=false,version=0
const future=[]
let method='append'
const snapshot=()=>({rows:structuredClone(order),method})
function restore(state){
 order=state.rows;method=state.method
 version++;$('verified').hidden=true;drawBoard()
}
const compactOrder=()=>{
 const used=files.filter(Boolean)
 return order.map(([s,p,r])=>[used.indexOf(files[s]),p,r])
}
const counts=()=>files.filter(Boolean).map(f=>f.pages.length)
const canonical=()=>files.filter(Boolean).flatMap((x,s)=>x.pages.map((_,p)=>[s,p,0]))
function describe(layout){
 const text={reverse:'Intercalar con reversos invertidos',direct:'Intercalar sin invertir',append:'Conservar el orden de entrada'}
 if(layout.mode==='positions'){
  const lost=layout.counts.reduce((a,b)=>a+b,0)-layout.order.length
  return `Selección por posición · entradas de ${layout.counts.join(' y ')} pág. · salida de ${layout.order.length} pág. · ${lost} omitidas. Solo se aplica a entradas de estos tamaños.`
 }
 return text[layout.mode]+' · giros por archivo de '+layout.turns.join('° y ')+'°. Se adapta a nuevas cantidades de hojas.'
}
function template(){
 const sizes=counts(), rows=compactOrder(), schema='trazo-pdf/1'
 const turns=sizes.map((_,s)=>rows.find(row=>row[0]===s)?.[2]??0)
 if(rows.length===sizes.reduce((a,b)=>a+b,0)&&rows.every(([s,,r])=>r===turns[s])){
  const flat=canonical()
  if(method==='append'&&rows.every(([s,p],i)=>flat[i][0]===s&&flat[i][1]===p))return {schema,mode:'append',turns}
  if(sizes.length===2&&sizes[0]===sizes[1]){
   for(const mode of ['reverse','direct']){
    if(method!==mode)continue
    if(rows.every(([s,p],i)=>s===i%2 && p===(s&&mode==='reverse'?sizes[1]-1-Math.floor(i/2):Math.floor(i/2))))return {schema,mode,turns}
   }
  }
 }
 return {schema,mode:'positions',counts:sizes,order:rows}
}
function refreshEditing(){
 for(const id of ['batch','ranges','templateBtn'])$(id).disabled=busy||!order.length
 $('redo').disabled=busy||!future.length
 $('append').disabled=busy||!files.every(Boolean)
 $('save').disabled=busy||!order.length||order.length>250
 if(order.length>250)$('boardHint').textContent='Selecciona un máximo de 250 páginas antes de guardar.'
}
$('redo').onclick=()=>{
 if(!future.length)return
 history.push(snapshot())
 restore(future.pop())
 add('redo','Rehacer la última edición deshecha.')
}
$('append').onclick=()=>{
 replaceOrder(originals(),false,'append')
 add('append','Unir las páginas de {{anversos}} y {{reversos}} en su orden original.')
 $('boardHint').textContent='Se han unido las dos pilas originales.'
}
$('batch').onchange=e=>{
 const value=e.target.value
 e.target.value=''
 if(!value)return
 const degrees=value==='flip'?180:90
 const stack=value==='all'?null:value==='0'?0:1
 if(stack!=null&&!order.some(row=>row[0]===stack))return message('No hay páginas de esa pila en la copia.',true)
 const next=order.map(([s,p,r])=>[s,p,stack===null||s===stack?(r+degrees)%360:r])
 replaceOrder(next,false,method)
 add('batch',`Girar ${degrees}° a la derecha ${stack===null?'todas las páginas':'la pila '+(stack===0?'A':'B')}.`)
}
function selection(){
 const raw=$('positions').value.trim()
 const numbers=[]
 if(!raw||raw.length>1200)throw Error('Indica las páginas que quieres conservar.')
 for(const piece of raw.split(',')){
  const match=piece.trim().match(/^(\d{1,3})(?:\s*-\s*(\d{1,3}))?$/)
  if(!match)throw Error('Revisa las comas y los guiones.')
  const a=Number(match[1]),b=Number(match[2]??a)
  if(Math.min(a,b)<1||Math.max(a,b)>order.length)throw Error('Hay una posición fuera del documento.')
  for(let i=a;;i+=a<=b?1:-1){
   if(numbers.includes(i))throw Error('Hay páginas repetidas. Cada posición debe aparecer una sola vez.')
   numbers.push(i)
   if(numbers.length>250)throw Error('Se admiten hasta 250 páginas de salida.')
   if(i===b)break
  }
 }
 return numbers
}
function previewRange(){
 try{
  const rows=selection()
  $('rangeInfo').textContent=`${rows.length} páginas en la copia. Se omiten ${order.length-rows.length}.`
  $('applyRange').disabled=false
 }catch(e){$('rangeInfo').textContent=e.message;$('applyRange').disabled=true}
}
$('ranges').onclick=()=>{
 $('picker').showModal()
 $('positions').value='1-'+order.length
 previewRange()
 $('positions').select()
}
$('rangeClose').onclick=()=>$('picker').close()
$('positions').oninput=previewRange
for(const [id,parity] of [['odd',1],['even',0]]) $(id).onclick=()=>{
 $('positions').value=order.map((_,i)=>i+1).filter(n=>n%2===parity).join(', ')
 previewRange()
}
$('reverseAll').onclick=()=>{$('positions').value=order.length+'-1';previewRange()}
$('rangeForm').onsubmit=e=>{
 e.preventDefault()
 const rows=selection()
 const targets=rows.map(n=>order[n-1])
 $('picker').close();replaceOrder(targets)
 const text=$('positions').value.trim()
 if(text.length>265){
  add('range','Conservar las posiciones indicadas en la plantilla revisada.',{pending:true})
 }else add('range','Conservar estas posiciones en este orden. '+text+'.')
 $('boardHint').textContent=`Selección aplicada · ${targets.length} páginas en la copia.`
}
let currentPage=0,renderId=0
async function zoomPage(i){
 if(i<0||i>=order.length)return
 currentPage=i
 const marker=++renderId
 const [s,p,r]=order[i]
 $('prevPage').disabled=i===0;$('nextPage').disabled=i===order.length-1
 $('numberPage').textContent=`${i+1} de ${order.length}`
 $('viewInfo').textContent='Preparando imagen local…'
 $('large').hidden=true
 if(!$('viewer').open)$('viewer').showModal()
 try{
  const {image}=await api('detail',{data:files[s].raw,page:p,turn:r})
  if(marker!==renderId||!$('viewer').open)return
  $('large').src='data:image/png;base64,'+image
  $('large').alt='Página '+(i+1)+' de la copia'
  $('large').hidden=false
  $('magnifier').scrollTo(0,0)
  $('viewInfo').textContent=`Archivo ${s?'B':'A'} · página original ${p+1} · giro adicional ${r}°.`
 }catch(e){if(marker===renderId)$('viewInfo').textContent=e.message}
}
$('zoom').onchange=()=>{
 const zoom=$('zoom').value
 const fit=zoom==='fit'
 Object.assign($('large').style,{width:fit?'auto':zoom+'%',maxWidth:fit?'100%':'none',maxHeight:fit?'64vh':'none'})
}
$('viewerClose').onclick=()=>$('viewer').close()
$('viewer').onclose=()=>{++renderId;$('large').removeAttribute('src')}
$('prevPage').onclick=()=>zoomPage(currentPage-1)
$('nextPage').onclick=()=>zoomPage(currentPage+1)
$('rotateView').onclick=()=>{change(currentPage,'rotate');zoomPage(currentPage)}
$('viewer').onkeydown=e=>{
 if(e.target.tagName==='SELECT')return
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
  e.preventDefault();zoomPage(currentPage+(e.key==='ArrowRight'?1:-1))
 }
}
let loaded,loadedMode,readId=0
$('templateBtn').onclick=()=>{
 loaded=null
 $('planDesc').textContent=describe(template())
 $('patternText').textContent=''
 $('applyPattern').hidden=true
 $('savePattern').disabled=order.length>250
 $('patterns').showModal()
}
$('patternClose').onclick=()=>$('patterns').close()
$('patterns').onclose=()=>{++readId;loaded=null}
$('savePattern').onclick=()=>{
 const data=JSON.stringify(template(),null,2)
 save('plantilla-trazo.json',new Blob([data],{type:'application/json'}))
}
$('openPattern').onclick=()=>$('patternFile').click()
$('patternFile').onchange=async e=>{
 const f=e.target.files[0],key=++readId
 e.target.value=''
 if(!f)return
 $('applyPattern').hidden=true;loaded=null
 try{
  if(f.size>32768)throw Error('Plantilla demasiado grande.')
  const layout=JSON.parse(await f.text())
  const result=await api('layout',{layout,counts:counts()})
  if(key!==readId)return
  const sources=files.map((f,i)=>f?i:null).filter(i=>i!=null)
  loadedMode=layout.mode
  loaded=result.order.map(([s,p,r])=>[sources[s],p,r])
  $('patternText').textContent=describe(layout)+`\n${loaded.length} páginas de salida · ${result.omitted} omitidas.\n`+loaded.slice(0,18).map(([s,p,r])=>(s?'B':'A')+(p+1)+(r?' ('+r+'°)':'')).join(' → ')+(loaded.length>18?' …':'')
  $('applyPattern').hidden=false
 }catch(err){if(key===readId)$('patternText').textContent=err instanceof SyntaxError?'El archivo no es una plantilla JSON válida.':err.message}
}
$('applyPattern').onclick=()=>{
 if(!loaded)return
 const result=loaded
 $('patterns').close()
 replaceOrder(result,false,loadedMode)
 add('layout','Aplicar la plantilla de páginas revisada y comprobar el resultado antes de guardar.')
 $('boardHint').textContent='Plantilla aplicada a la copia. Comprueba todas las páginas antes de guardar.'
}

function originals(){
 return files.flatMap((x,s)=>x?x.pages.map((_,p)=>[s,p,0]):[])
}
function replaceOrder(rows,reset=false,nextMethod='positions') {
 future.length=0
 if(reset) history.length=0
 else history.push(snapshot())
 method=reset?'append':nextMethod
 version++
 if(reset)$('boardHint').textContent='Arrastra una página o usa sus controles para moverla.'
 if(history.length>80)history.shift()
 order=rows
 $('verified').hidden=true
 drawBoard()
}
function move(i,j){
 if(i===j||i<0||j<0||j>=order.length)return
 const next=structuredClone(order)
 next.splice(j,0,...next.splice(i,1))
 replaceOrder(next)
 add(i<j?'right':'left',`Mover la página en posición ${i+1} a la posición ${j+1}.`)
}
function change(i,op) {
 const next=structuredClone(order)
 if(op==='rotate')next[i][2]=(next[i][2]+90)%360
 else next.splice(i,1)
 replaceOrder(next)
 add(op,op==='rotate'?`Girar la página ${i+1} noventa grados a la derecha.`:`Quitar la página ${i+1} de la copia.`)
}
function drawBoard(){
 files.forEach((x,i)=>{
  $(i?'back':'front').querySelector('em').textContent=x?((x.demo?'Ejemplo':'Archivo local')+' · '+x.pages.length+' pág.'):'Elegir PDF'
 })
 $('count').textContent=order.length+' páginas'
 $('undo').disabled=!history.length||busy
 refreshEditing()
 $('mix').disabled=!files.every(Boolean)||busy
 $('front').disabled=$('back').disabled=$('example').disabled=busy
 $('sheetStatus').textContent=busy?'Procesando…':(history.length?'Copia en edición':'Vista previa')
 const nodes=order.map(([s,p,r],i)=>{
  const page=el('div','page')
  page.draggable=!busy
  page.ondragstart=e=>{drag=i;e.dataTransfer.setData('text/plain',String(i))}
  page.ondragover=e=>{e.preventDefault();page.classList.add('over')}
  page.ondragleave=()=>page.classList.remove('over')
  page.ondragend=()=>{drag=null;page.classList.remove('over')}
  page.ondrop=e=>{e.preventDefault();page.classList.remove('over');if(drag!==null&&!busy)move(drag,i);drag=null}
  const paper=el('div','paper')
  paper.tabIndex=busy?-1:0
  paper.setAttribute('role','button')
  paper.setAttribute('aria-label','Ampliar página '+(i+1))
  paper.onclick=()=>{if(!busy)zoomPage(i)}
  paper.onkeydown=e=>{
   if(e.key==='Enter'||e.key===' '){e.preventDefault();paper.click()}
  }
  const img=el('img')
  img.alt='Vista de '+(s?'reversos':'anversos')+', página '+(p+1)
  img.src='data:image/jpeg;base64,'+files[s].pages[p]
  img.style.transform=`rotate(${r}deg) scale(${r%180?.75:1})`
  paper.append(img)
  const source=el('div','id')
  source.append(el('span',null,'Pág. '+(i+1)),el('b',s?'b':'',(s?'B':'A')+(p+1)))
  const bar=el('div','tools')
  function control(label,key,fn,off){
   return button(label+' · página '+(i+1),key,()=>{
    fn()
    const next=$('pages').children[Math.min(order.length-1,i)]?.querySelector('button:not(:disabled)')
    next?.focus({preventScroll:true})
   },off||busy)
  }
  bar.append(control('Mover antes','left',()=>move(i,i-1),i===0),
   control('Mover después','right',()=>move(i,i+1),i===order.length-1),
   control('Girar','rotate',()=>change(i,'rotate')),control('Quitar','trash',()=>change(i,'remove')))
  page.append(paper,source,bar)
  return page
 })
 $('pages').replaceChildren(...nodes)
 if(!order.length)$('pages').append(el('p',null,'Elige un PDF o carga un ejemplo.'))
}
async function job(task){
 if(busy)return
 busy=true;drawBoard()
 try{await task()}catch(e){message(e.message,true)}finally{busy=false;drawBoard()}
}
function demo(n,initial=false){
 return job(async()=>{
  if(n==='clear'){files.fill(null);replaceOrder([],true);return}
  const data=await api('example',{n:n==='x'?3:Number(n),missing:n==='x'})
  data.files.forEach((raw,i)=>files[i]={raw,pages:data.pages[i],demo:true})
  replaceOrder(originals(),true)
  if(!initial&&steps.length) add('demo','Cargar de nuevo las dos pilas de demostración.')
  else if(!steps.length){
   add('front','Abrir {{anversos}} en orden ascendente.',{seed:true})
   add('back','Abrir {{reversos}} en orden descendente.',{seed:true})
  }
 })
}
$('example').onchange=e=>{if(e.target.value)demo(e.target.value);e.target.value=''}
for(const [i,k] of ['front','back'].entries())$(k).onclick=()=>{slot=i;$('pick').click()}
$('pick').onchange=e=>{
 const file=e.target.files[0]
 e.target.value=''
 if(!file)return
 const current=slot
 job(async()=>{
  const raw=await pdf64(file)
  const {pages}=await api('preview',{data:raw})
  if(files[1-current]?.demo)files[1-current]=null
  if(files[current]?.demo&&steps.length===2&&steps.every(x=>!x.edited)&&steps[0].code==='front'&&steps[1].code==='back'){
   steps.length=0;insertAt=null
  }
  files[current]={raw,pages}
  replaceOrder(originals(),true)
  add(current?'back':'front',current?'Abrir {{reversos}}.':'Abrir {{anversos}}.')
 })
}
$('mix').onclick=()=>{
 const n=files[0].pages.length,m=files[1].pages.length,rev=$('reverse').checked
 if(n!==m){
  message(`Pilas incompatibles (${n} y ${m}). Revisa los reversos.`,true)
  $('boardHint').textContent='Faltan caras. Revisa las pilas antes de intercalar.'
  return
 }
 const rows=[]
 for(let i=0;i<n;i++)rows.push([0,i,0],[1,rev?n-i-1:i,0])
 replaceOrder(rows,false,rev?'reverse':'direct')
 $('boardHint').textContent='Comprueba que cada cara esté junto a su reverso.'
 add(rev?'reverse':'direct',rev?'Invertir los reversos e intercalar ambas pilas.':'Intercalar las pilas en su orden actual.')
}
$('undo').onclick=()=>{future.push(snapshot());restore(history.pop());add('undo','Deshacer la última edición.')}
$('save').onclick=()=>job(async()=>{
 const used=files.filter(Boolean)
 const rows=order.map(([s,p,r])=>[used.indexOf(files[s]),p,r])
 const result=await api('export',{files:used.map(x=>x.raw),order:rows})
 save('trazo-copia.pdf',blob(result.pdf,'application/pdf'))
 $('verified').hidden=false
 $('verified').replaceChildren(`Verificadas ${rows.length} páginas.`,button('Descargar informe',null,()=>save('verificacion.json',JSON.stringify(result.audit,null,2))))
 add('export','Guardar la copia en {{salida}} y verificar el orden.')
})
let generatedLayout=null
$('build').onclick=()=>{
 if(busy)return message('Espera a que termine la operación PDF.',true)
 if(steps.some(x=>x.pending||!x.text.trim()))return message('Describe y revisa los pasos pendientes.',true)
 const rules=steps.map(x=>x.code).filter(code=>!['front','back','demo','export'].includes(code))
 const ok=order.length>0&&order.length<=250&&!!files[0]&&rules.length>0&&!rules.some(x=>['note','control'].includes(x))
 const layout=ok?template():null
 const simple=ok&&rules.length===1&&['reverse','direct'].includes(rules[0])&&
  steps.slice(steps.findIndex(x=>x.code===rules[0])+1).every(x=>x.code==='export')&&
  layout.mode===rules[0]&&layout.turns.every(t=>!t)
 generatedLayout=ok&&!simple?layout:null
 $('recipe').disabled=!ok;$('recipe').checked=ok&&!steps.some(x=>x.edited)
 $('recipeWhy').textContent=ok?'Solo se repite la edición PDF final. '+describe(layout):'Guía manual. Para repetir una edición, usa solo acciones del editor, con el archivo A y hasta 250 páginas de salida.'
 if(!manualGoal){
  $('slug').value=simple?'intercalar-escaneos':ok?'repetir-edicion-pdf':'mi-procedimiento'
  $('goal').value=simple?'Intercalar un expediente escaneado por ambas caras':ok?'Repetir la edición de páginas con la plantilla PDF revisada':''
  $('check').value=ok?'Comprobar el orden, los giros y el total de páginas de la copia.':''
 }
 invalidate();$('specError').textContent='';$('export').showModal()
}
$('close').onclick=()=>$('export').close()
$('spec').oninput=e=>{if(['goal','slug','check'].includes(e.target.id))manualGoal=true;$('downloads').hidden=true}
$('spec').onsubmit=async e=>{
 e.preventDefault()
 $('specError').textContent=''
 const spec={slug:$('slug').value,goal:$('goal').value,check:$('check').value,recipe:$('recipe').checked,
  reviewed:$('reviewed').checked,steps:steps.map(({code,text,key,pending})=>({code,text,key,pending}))}
 try{
  if(spec.recipe&&generatedLayout)Object.assign(spec,{layout:generatedLayout,counts:counts(),result:compactOrder()})
  const data=await api('skill',spec)
  $('preview').textContent=data.md
  $('manifest').textContent='ZIP · SKILL.md, guia.md, teclado.md'+(spec.layout?', layout.json':'')+(spec.recipe?', scripts/replay.py y scripts/requirements.txt.':'.')
  $('zip').onclick=()=>save(spec.slug+'.zip',blob(data.zip,'application/zip'))
  $('md').onclick=()=>save('SKILL.md',data.md)
  $('guide').onclick=()=>save('guia.md',data.guide)
  $('keys').onclick=()=>save('teclado.md',data.keys)
  $('downloads').hidden=false;$('downloads').scrollIntoView({block:'end'})
 }catch(e){$('specError').textContent=e.message}
}
document.querySelectorAll('input,textarea').forEach(e=>{e.spellcheck=false;e.autocomplete='off'})
demo(2,true)
