'use strict'
const $=id=>document.getElementById(id)
const en=document.documentElement.lang==='en'
const t=(es,eng)=>en?eng:es
const root=new URL('.',document.currentScript.src)
let output='',layout=null,combined=false
function refresh(){
 output='';layout=null
 const a=$('front').value,b=$('back').value,reverse=$('reverse').checked
 $('pairing').replaceChildren()
 $('sequence').textContent=''
 $('alert').hidden=true
 $('notice').textContent=t('JSON para dos archivos originales. No incluye el PDF.','JSON for two original files. No PDF content.')
 $('amount').textContent=''
 $('alert').textContent=''
 if(![a,b].every(x=>/^[1-9][0-9]{0,2}$/.test(x)&&Number(x)<=125)){
  $('alert').textContent=t('Indica de 1 a 125 páginas enteras por pila.','Enter a whole number of pages from 1 to 125 per stack.')
 }else if(Number(a)!==Number(b)){
  $('alert').textContent=t('Las pilas tienen distinto tamaño. Revisa si falta una cara o hay páginas repetidas.','The stacks have different sizes. Check for missing sides or duplicate pages.')
 }else{
  const n=Number(a),seq=[]
  for(let i=0;i<n;i++){
   const back=reverse?n-i:i+1
   seq.push(i+1,n+back)
   if(i<3){
    for(const tag of ['A'+(i+1),'B'+back]){
     const chip=document.createElement('b')
     chip.textContent=tag
     $('pairing').append(chip)
    }
   }
  }
  if(n>3)$('pairing').append(document.createTextNode('…'))
  output=seq.join(', ')
  layout={schema:'trazo-pdf/1',mode:reverse?'reverse':'direct',turns:[0,0]}
  $('amount').textContent=t('Páginas en la copia · ','Pages in the copy · ')+seq.length
  $('sequence').textContent=output
 }
 $('alert').hidden=!!layout
 $('pairing').hidden=$('sequence').hidden=!layout
 $('copy').disabled=$('download').disabled=!layout
}
function load(a,b){
 $('front').value=a;$('back').value=b;$('reverse').checked=true;refresh()
}
for(const id of ['front','back','reverse'])$(id).oninput=refresh
$('reset').onclick=()=>load(3,3)
$('hundred').onclick=()=>load(100,100)
$('missing').onclick=()=>load(3,2)
$('copy').onclick=async()=>{
 if(!layout)return
 try{
  await navigator.clipboard.writeText(output)
  $('notice').textContent=t('Secuencia copiada.','Sequence copied.')
 }catch{
  const range=document.createRange()
  range.selectNodeContents($('sequence'))
  const selected=getSelection()
  selected.removeAllRanges();selected.addRange(range)
  $('notice').textContent=t('Secuencia seleccionada. Usa la opción Copiar del navegador.','Sequence selected. Use your browser’s Copy action.')
 }
}
$('download').onclick=()=>{
 if(!layout)return
 const a=document.createElement('a')
 a.download='trazo-layout.json'
 a.href=URL.createObjectURL(new Blob([JSON.stringify(layout,null,2)],{type:'application/json'}))
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
 $('notice').textContent=t('La plantilla se adapta al tamaño de dos pilas iguales al abrir los PDF en Trazo.','The template adapts to two equal stacks when you open the PDFs in Trazo.')
}
function example(){
 const numbers=combined?[1,2,3,4,5,6]:[1,3,5,6,4,2]
 $('examplePages').replaceChildren(...numbers.map(n=>{
  const img=document.createElement('img')
  img.src=new URL('sample-'+n+'.jpg',root).href
  img.alt=t('Página ','Page ')+n
  img.width=360;img.height=480
  return img
 }))
 $('exampleText').textContent=(combined?t('Copia ordenada · ','Ordered copy · '):t('Antes de intercalar · ','Before interleaving · '))+numbers.join(' · ')
 $('combine').querySelector('span').textContent=combined?t('Restablecer ejemplo','Reset sample'):t('Intercalar el ejemplo','Interleave sample')
 $('combine').setAttribute('aria-pressed',String(combined))
}
$('combine').onclick=()=>{combined=!combined;example()}
refresh();example()
