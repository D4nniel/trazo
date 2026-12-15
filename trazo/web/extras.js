export function utilities({$,el,api,save,message,blob,pdf64}){
 const hints={
  compare:'Detecta cambios de texto, imagen, tamaño, orientación, enlaces y marcadores. Ignora fechas de metadatos.',
  fields:'Propone equivalencias de nombres para revisión. Solo se comparan nombres y tipos de campo.',
  bookmarks:'Divide por marcadores del primer nivel. Revisa las secciones antes de guardar el ZIP.',
  patch:'Detecta candidatos Patch T con barras en la parte superior o izquierda. Mantén la orientación. Verifica cada número antes de excluir una hoja.',
  sound:'Escucha una columna numérica. El cero tiene un tono grave, el vacío es silencio y el empate lleva un toque agudo. Máximo de 600 filas.',
  issue:'Genera un borrador privado con una regresión sintética, comandos y resultados. No se conecta a GitHub.'
 }
 let audioURL='',run=0
 function reset(){
  run++
  $('result').replaceChildren()
  $('getResult').hidden=true
  $('getResult').onclick=null
  if(audioURL)URL.revokeObjectURL(audioURL)
  audioURL=''
 }
 function setup(){
  reset()
  const op=$('tool').value
  $('explain').textContent=hints[op]
  const box=$('toolInputs')
  box.replaceChildren()
  function field(label,type,id,accept){
   const input=el('input')
   input.id=id;input.type=type;input.required=type!=='checkbox'
   if(accept) input.accept=accept
   const line=el('label',type==='checkbox'?'checkline':'field',label)
   if(type==='checkbox')line.prepend(input)
   else line.append(input)
   box.append(line)
   return input
  }
  if(op==='issue')field('Usar un lote incompleto','checkbox','missing')
  else if(op==='sound'){
   field('Tabla CSV','file','csv','.csv')
   field('Nombre de la columna','text','column').value='valor'
  }else{
   field('Documento original','file','first','.pdf')
   if(['compare','fields'].includes(op))field('Segunda versión','file','second','.pdf')
  }
 }
 function table(head,rows){
  const t=el('table')
  for(const row of [head,...rows]){
   const tr=el('tr')
   for(const x of row)tr.append(el(row===head?'th':'td',null,String(x)))
   t.append(tr)
  }
  return t
 }
 function offer(label,handler){
  $('getResult').textContent=label
  $('getResult').onclick=handler
  $('getResult').hidden=false
 }
 $('tool').onchange=setup
 $('toolInputs').oninput=reset
 $('utility').onsubmit=async e=>{
  e.preventDefault();reset()
  const op=$('tool').value,box=$('result'),id=run
  try{
   if(op==='issue'){
    const data=await api('issue',{missing:$('missing').checked})
    if(id!==run)return
    box.append(el('pre',null,data.text))
    offer('Borrador Markdown',()=>save('incidencia.md',data.text))
    return
   }
   const args={tool:op}
   if(op==='sound'){
    const file=$('csv').files[0]
    if(file.size>1048576)throw Error('Usa un CSV de hasta 1 MiB.')
    args.column=$('column').value; args.csv=await file.text()
   }else args.files=await Promise.all(Array.from($('toolInputs').querySelectorAll('input'),x=>pdf64(x.files[0])))
   const data=await api('extra',args)
   if(id!==run)return
   if(data.plan){
    box.append(el('p',null,'Páginas excluidas · '+(data.plan.excluded.join(', ')||'Ninguna')),
      table(['Archivo','Desde','Hasta'],data.plan.parts.map(x=>[x.file,x.start,x.end])))
    offer('Confirmar y guardar ZIP',async()=>{
     try{
      if(!confirm('¿Verificaste los límites, las páginas excluidas y los nombres de los archivos?'))return
      const result=await api('extra',{...args,confirm:data.plan})
      if(id===run&&result.file)save('partes.zip',blob(result.file,'application/zip'))
     }catch(e){message(e.message,true)}
    })
   }else if(data.events){
    const sound=blob(data.file,'audio/wav')
    const a=el('audio');a.controls=true;a.src=audioURL=URL.createObjectURL(sound)
    box.append(a,table(['Fila','Valor','Señal','Segundo'],data.events.map(x=>[x.row,x.value??'—',x.kind+(x.tie?' · empate':''),x.time.toFixed(1)])))
    offer('Guardar WAV',()=>save('serie.wav',sound))
   }else if(op==='compare'){
    const names={text:'texto',rotation:'orientación',links:'enlaces',size:'tamaño',pixels:'imagen',added:'añadida',removed:'retirada'}
    box.append(el('p',null,(data.passed?'Coinciden las páginas comprobadas.':'Se encontraron diferencias.')+(data.bookmarks_changed?' Cambiaron los marcadores.':'')))
    if(data.pages.length)box.append(table(['Página','Cambios'],data.pages.map(x=>[x.page,x.changes.map(k=>names[k]).join(', ')])))
    offer('Informe JSON',()=>save('diferencias.json',JSON.stringify(data,null,2)))
   }else{
    box.append(el('p',null,`${data.identical_names.length} nombres coinciden. ${data.type_changed.length} tipos cambiaron.`))
    for(const [title,arr] of [['Retirados',data.removed],['Añadidos',data.added],['Cambios de tipo',data.type_changed]])
     if(arr.length)box.append(el('p',null,title+' · '+arr.join(', ')))
    if(data.removed.length)box.append(table(['Anterior','Posibles equivalencias'],Object.entries(data.review).map(([k,v])=>[k,v.join(', ')||'Revisión manual'])))
   }
  }catch(e){message(e.message,true)}
 }
 setup()
}
