const $=id=>document.getElementById(id)
const worker=new Worker('worker.js')
let compare=false, files=[], url, busy=false
const icon='<svg width="46" height="46" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M28 36h8a10 10 0 0 0 0-20A14 14 0 0 0 9 19a9 9 0 0 0 2 17h9M24 42V21m-8 8 8-8 8 8"/></svg>'
function theme(day){
  document.body.classList.toggle('day',day)
  $('theme').innerHTML='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round">'+(day?'<path d="M21 13A9 9 0 1 1 11 3Q8 16 21 13Z"/>':'<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>')+'</svg>'
  landscape()
}
theme(localStorage.theme==='day')
$('theme').onclick=()=>{theme(!document.body.classList.contains('day'));localStorage.theme=document.body.className}
function node(tag,value,parent,cls=''){
  const el=document.createElement(tag)
  el.className=cls
  el.textContent=value
  parent.append(el)
  return el
}
function reset(){
  URL.revokeObjectURL(url)
  $('results').hidden=true
  $('results').replaceChildren()
  $('status').textContent=''
}
function ready(){
  $('run').disabled=busy||!files[0]||(compare&&!files[1])
  $('run').textContent=busy?'Processing…':compare?'Compare files  →':'Clean workbook  →'
  document.querySelectorAll('input,nav button').forEach(el=>el.disabled=busy)
}
function page(mode){
  compare=mode
  reset()
  files=[]
  $('clean').setAttribute('aria-pressed',!mode)
  $('compare').setAttribute('aria-pressed',mode)
  $('options').hidden=mode
  document.querySelector('h1').textContent=mode?'Compare fees':'Clean fee sheets'
  $('intro').textContent=mode?'Match payments and find missing entries.':'Get your Excel workbook ready for ERP upload.'
  $('title').textContent=mode?'Upload workbooks':'Upload workbook'
  $('zones').replaceChildren()
  const labels=mode?['Main · Long format','Sorted · Wide format']:['Drop your Excel file here']
  labels.forEach((label,i)=>{
    const zone=node('label','',$('zones'),'zone')
    zone.innerHTML=icon
    const name=node('strong',label,zone)
    const hint=node('span','',zone)
    hint.innerHTML=(mode?'Drop file or ':'or ')+'<b>browse files</b> &nbsp; · &nbsp; .xlsx'
    const input=node('input','',zone)
    input.type='file'
    input.accept='.xlsx'
    input.setAttribute('aria-label',label)
    function select(file){
      if(!file||busy)return
      reset()
      if(!/\.xlsx$/i.test(file.name)){
        $('status').textContent='Choose an Excel workbook ending in .xlsx.'
        files[i]=null
        name.textContent=label
        hint.textContent='Browse files · .xlsx'
      }else{
        files[i]=file
        name.textContent=file.name
        hint.textContent=(mode?label+' · ':'')+Math.ceil(file.size/1024)+' KB · Click to replace'
      }
      ready()
    }
    input.onchange=()=>select(input.files[0])
    zone.ondragover=e=>{e.preventDefault();zone.classList.add('over')}
    zone.ondragleave=()=>zone.classList.remove('over')
    zone.ondrop=e=>{e.preventDefault();zone.classList.remove('over');select(e.dataTransfer.files[0])}
  })
  ready()
}
$('clean').onclick=()=>{if(compare)page(false)}
$('compare').onclick=()=>{if(!compare)page(true)}
$('fill').onchange=()=>{$('fields').hidden=!$('fill').checked}
$('options').oninput=reset
$('guide').onclick=()=>{
  $('help').replaceChildren()
  for(const line of compare?[
    'Main needs one row per fee head with Enrollment, AdmissionNo, ReceiptDate, FeeHeadName, ModeOfPayment and Amount.',
    'Sorted needs one row per receipt, with fee columns between RecStatus and Total.',
    'Each payment can match once. The export keeps unmatched Main rows.'
  ]:[
    'Choose an .xlsx file with a sheet named UPLOAD FEES or FEES UPLOAD.',
    'Keep the header row, including AdmissionNo, ReceiptDate, FeeHeadName and Amount. Leave merged cells and blank separators in place.',
    'ExcelBOT fills merged cells, cleans fee names and checks totals. Review warnings before uploading to your ERP.'
  ])node('p',line,$('help'))
  $('help').parentElement.showModal()
}
$('close').onclick=()=>$('help').parentElement.close()
function finish(error){
  busy=false
  ready()
  $('status').textContent=error||''
}
$('run').onclick=async()=>{
  reset()
  busy=true
  ready()
  $('status').textContent='Processing on this device. The first run may take a moment.'
  try{
    const buffers=await Promise.all(files.map(file=>file.arrayBuffer()))
    worker.postMessage({compare,first:new Uint8Array(buffers[0]),second:new Uint8Array(buffers[1]),fill:$('fill').checked,account:$('account').value,bank:$('bank').value},buffers)
  }catch(e){finish(e.message)}
}
worker.onerror=()=>finish('Could not start Excel tools. Reload and try again.')
worker.onmessage=({data:{error,report:r,bytes}})=>{
  finish(error)
  if(error)return
  const panel=$('results')
  panel.hidden=false
  const row=node('div','',panel,'row')
  node('h2',compare?'Comparison complete':r.amounts_match?'Fee totals match':'Check fee totals',row,!compare&&!r.amounts_match?'alert':'')
  const link=node('a',compare?'Download unmatched rows ↓':'Download cleaned file ↓',row,'primary')
  link.href=url=URL.createObjectURL(new Blob([bytes],{type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}))
  link.download=files[0].name.slice(0,-5)+(compare?'_unmatched':'_cleaned')+'.xlsx'
  const metrics=node('div','',panel,'metrics')
  for(const [key,val] of (compare?[['Main rows',r.total_main_rows],['Matches removed',r.matched_rows_removed],['Remaining',r.remaining_rows]]:[
    ['Cleaned rows',r.rows_after],['Students',r.unique_students_after],['Original total',r.total_amount_before_str],['Cleaned total',r.total_amount_after_str]])){
    const card=node('div','',metrics)
    node('span',key,card)
    node('strong',val,card)
  }
  function section(title,lines){
    const details=node('details','',panel)
    node('summary',title,details)
    for(const line of lines)node('p',line,details)
    return details
  }
  if(compare){
    const names=Object.entries(r).filter(([k,v])=>k.startsWith('unrecognized_')&&v.length).map(([k,v])=>k.slice(13).replaceAll('_',' ')+' — '+v.join(', '))
    section('Unrecognized names',names.length?names:['No unrecognized names.'])
  }else{
    section('Warnings ('+r.warnings.length+')',r.warnings.length?r.warnings:['No warnings.']).open=!!r.warnings.length
    section('Cleaning details',Object.entries(r).filter(([k,v])=>!Array.isArray(v)&&!k.endsWith('_str')).map(([k,v])=>k.replaceAll('_',' ')+' — '+v))
  }
  const preview=section('Preview ('+r.preview_rows.length+')',[])
  preview.open=true
  if(r.preview_rows.length){
    const table=node('table','',node('div','',preview,'scroll'))
    const keys=Object.keys(r.preview_rows[0])
    const header=node('tr','',table)
    keys.forEach(k=>node('th',k,header))
    for(const item of r.preview_rows){
      const tr=node('tr','',table)
      keys.forEach(k=>node('td',item[k]??'',tr))
    }
  }else node('p',compare?'All Main rows matched.':'No rows to preview.',preview)
  node('button','Start over',panel).onclick=()=>{page(compare);window.scrollTo(0,0)}
  panel.focus()
  panel.scrollIntoView({block:'start'})
}
page(false)
