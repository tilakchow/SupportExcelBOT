const $=id=>document.getElementById(id)
const worker=new Worker('worker.js')
let compare=false, files=[], url, busy=false
const shapes={
  wand:'M4 20l-1-1L15 7l2 2L5 21zM12 10l2 2M6 2v6M3 5h6M19 13v6M16 16h6M18 2v3M16.5 3.5h3',
  compare:'M3 7h18l-4-4M21 17H3l4 4',
  book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
  play:'M8 5v14l11-7z',
  bank:'M2 9l10-6 10 6H2M5 12v6m5-6v6m4-6v6m5-6v6M2 21h20',
  info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 11v5m0-9v.5',
  rows:'M3 4h18v16H3zM3 10h18M3 15h18M10 10v10',
  check:'M4 13l5 5L20 6',
  file:'M5 3h9l5 5v13H5zM14 3v6h5M9 13h6m-6 4h4',
  upload:'M12 16V3M6 9l6-6 6 6M3 15v5h18v-5'
}
function glyph(name){
 return '<svg width="20" height="20" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"><path d="'+shapes[name]+'"/></svg>'
}
document.querySelectorAll('[data-icon]').forEach(el=>el.innerHTML=glyph(el.dataset.icon))
function checklist(mode){
 const area=$('checks')
 area.replaceChildren()
 $('checkTitle').textContent=mode?'How matching works':'Sample changes'
 if(mode){
   for(const [shape,title,copy] of [
     ['rows','Group by enrollment','Fill missing admission numbers within the same enrollment.'],
     ['compare','Match payments','Each payment in Sorted can match one Main row.'],
     ['file','Review the difference','Download unmatched rows with their original formatting.']
   ]){
     const item=node('div','',area,'item')
     node('i','',item).innerHTML=glyph(shape)
     const block=node('div','',item)
     node('strong',title,block)
     node('p',copy,block)
   }
 }else{
   const toggle=node('div','',area,'switch')
   const before=node('button','Before',toggle)
   const after=node('button','After',toggle)
   const sample=node('div','',area,'exampleTable')
   const entries=[
    ['Admission no.','Blank','ADM001'],
    ['Receipt date','15/06/2023','15-Jun-23'],
    ['Fee head','Term Fee - TERM FEE 1','TERM FEE 1'],
    ['Amount','30,000','30,000']
   ]
   function show(cleaned){
     before.setAttribute('aria-pressed',!cleaned)
     after.setAttribute('aria-pressed',cleaned)
     sample.replaceChildren()
     for(const [name,raw,clean] of entries){
       const row=node('div','',sample,'entry')
       node('span',name,row)
       node('strong',cleaned?clean:raw,row,cleaned&&raw!==clean?'changed':'')
     }
   }
   before.onclick=()=>show(false)
   after.onclick=()=>show(true)
   show(false)
 }
 $('tip').textContent=mode?'Use a long-format Main file and a wide-format Sorted file.':'Any sheet name works. ExcelBOT detects fee columns in row 1.'
}
const icon='<i class="up">'+glyph('upload')+'</i>'
function theme(day){
  document.body.classList.toggle('day',day)
  $('theme').innerHTML='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round">'+(day?'<path d="M21 13A9 9 0 1 1 11 3Q8 16 21 13Z"/>':'<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>')+'</svg>'

}
theme(localStorage.theme!=='dark')
$('theme').onclick=()=>{theme(!document.body.classList.contains('day'));localStorage.theme=document.body.className||'dark'}
function node(tag,value,parent,cls=''){
  const el=document.createElement(tag)
  el.className=cls
  el.textContent=value
  parent.append(el)
  return el
}
function reset(){
  $('workspace').hidden=false
  document.querySelector('.hero').hidden=false
  $('status').className=''
  URL.revokeObjectURL(url)
  $('results').hidden=true
  $('results').replaceChildren()
  $('status').textContent=''
}
function clearSheet(){
  $('sheet').replaceChildren()
  $('sheetPicker').hidden=true
}
$('sheet').onchange=ready
function ready(){
  $('sheet').disabled=busy
  document.querySelectorAll('.remove').forEach(btn=>btn.disabled=busy)
  $('example').disabled=busy
  $('run').disabled=busy||!files[0]||(compare&&!files[1])||(!$('sheetPicker').hidden&&!$('sheet').value)
  $('run').textContent=busy?'Processing…':compare?'Compare files  →':'Clean workbook  →'
  document.querySelectorAll('input,nav button').forEach(el=>el.disabled=busy)
}
function page(mode){
  clearSheet()
  compare=mode
  checklist(mode)
  reset()
  files=[]
  $('clean').setAttribute('aria-pressed',!mode)
  $('compare').setAttribute('aria-pressed',mode)
  $('options').hidden=mode
  document.querySelector('h1').innerHTML=mode?'Compare <em>fee records.</em>':'Clean your <em>fee sheet.</em>'
  $('intro').textContent=mode?'Find unmatched payments across two workbooks.':'Fix formatting and verify totals before your ERP upload.'
  $('title').textContent=mode?'Upload workbooks':'Upload workbook'
  $('zones').replaceChildren()
  const labels=mode?['Main · Long format','Sorted · Wide format']:['Drop your Excel file here']
  const selectors=[]
  labels.forEach((label,i)=>{
    const holder=node('div','',$('zones'),'holder')
    const zone=node('label','',holder,'zone')
    const remove=node('button','×',holder,'remove')
    remove.hidden=true
    remove.setAttribute('aria-label',mode?(i?'Remove Sorted file':'Remove Main file'):'Remove file')
    remove.onclick=()=>{
      files[i]=null
      clearSheet()
      input.value=''
      reset()
      remove.hidden=true
      name.textContent=label
      hint.innerHTML=originalHint
      zone.classList.remove('selected')
      zone.firstElementChild.innerHTML=glyph('upload')
      ready()
      input.focus()
    }
    zone.innerHTML=icon
    const name=node('strong',label,zone)
    const hint=node('span','',zone)
    hint.innerHTML=(mode?'Drop file or ':'or ')+'<b>browse files</b> &nbsp; · &nbsp; .xlsx'
    const originalHint=hint.innerHTML
    const input=node('input','',zone)
    input.type='file'
    input.accept='.xlsx'
    input.setAttribute('aria-label',label)
    function select(file){
      if(!file||busy)return
      clearSheet()
      reset()
      if(!/\.xlsx$/i.test(file.name)){
        remove.hidden=true
        $('status').className='error'
        $('status').textContent='Choose an Excel workbook ending in .xlsx.'
        zone.classList.remove('selected')
        zone.firstElementChild.innerHTML=glyph('upload')
        files[i]=null
        name.textContent=label
        hint.textContent='Browse files · .xlsx'
      }else{
        remove.hidden=false
        files[i]=file
        zone.classList.add('selected')
        zone.firstElementChild.innerHTML=glyph('file')
        name.textContent=file.name
        hint.textContent=(mode?label+' · ':'')+Math.ceil(file.size/1024)+' KB · Click to replace'
      }
      ready()
    }
    selectors.push(select)
    input.onchange=()=>{select(input.files[0]);input.value=''}
    zone.ondragover=e=>{e.preventDefault();zone.classList.add('over')}
    zone.ondragleave=()=>zone.classList.remove('over')
    zone.ondrop=e=>{e.preventDefault();zone.classList.remove('over');select(e.dataTransfer.files[0])}
  })
  $('example').onclick=async()=>{
    const sampleNames=mode?['main','sorted']:['sample']
    busy=true
    ready()
    try{
      const samples=await Promise.all(sampleNames.map(async name=>{
        const res=await fetch(name+'.xlsx')
        if(!res.ok)throw Error('Sample unavailable.')
        return new File([await res.blob()],name+'.xlsx')
      }))
      busy=false
      samples.forEach((f,i)=>selectors[i](f))
      $('status').textContent='Sample data loaded. Run the tool to see the results.'
    }catch(err){finish(err.message)}
  }
  ready()
}
$('clean').onclick=()=>{if(compare)page(false);else if(!$("results").hidden)reset()}
$('compare').onclick=()=>{if(!compare)page(true);else if(!$("results").hidden)reset()}
$('fill').onchange=()=>{$('fields').hidden=!$('fill').checked}
$('options').oninput=reset
$('guide').onclick=()=>{
  $('help').replaceChildren()
  for(const line of compare?[
    'Main needs one row per fee head with Enrollment, AdmissionNo, ReceiptDate, FeeHeadName, ModeOfPayment and Amount.',
    'Sorted needs one row per receipt, with fee columns between RecStatus and Total.',
    'Each payment can match once. The export keeps unmatched Main rows.'
  ]:[
    'Any worksheet name works. If several sheets match, choose the one to clean.',
    'Keep the header row, including AdmissionNo, ReceiptDate, FeeHeadName and Amount. Leave merged cells and blank separators in place.',
    'ExcelBOT fills merged cells, cleans fee names and checks totals. Review warnings before uploading to your ERP.'
  ])node('p',line,$('help'))
  $('help').parentElement.showModal()
}
$('close').onclick=()=>$('help').parentElement.close()
function finish(error){
  busy=false
  ready()
  $('status').className=error?'error':''
  $('status').textContent=error?error.replace(/^.*Error: /,''):''
}
$('run').onclick=async()=>{
  reset()
  busy=true
  ready()
  $('status').className='processing'
  $('status').textContent='Processing on this device. The first run may take a moment.'
  try{
    const buffers=await Promise.all(files.map(file=>file.arrayBuffer()))
    worker.postMessage({compare,sheet:$('sheet').value,first:new Uint8Array(buffers[0]),second:new Uint8Array(buffers[1]),fill:$('fill').checked,account:$('account').value,bank:$('bank').value},buffers)
  }catch(e){finish(e.message)}
}
worker.onerror=()=>finish('Could not start Excel tools. Reload and try again.')
worker.onmessage=({data:{error,report:r,bytes}})=>{
  finish(error)
  if(error)return
  if(r.choices){
    $('sheet').replaceChildren(new Option('Select a worksheet',''))
    for(const name of r.choices)$('sheet').add(new Option(name,name))
    $('sheetPicker').hidden=false
    ready()
    $('sheet').focus()
    return
  }
  const panel=$('results')
  $('workspace').hidden=true
  document.querySelector('.hero').hidden=true
  panel.hidden=false
  const toolbar=node('div','',panel,'row toolbar')
  node('button','← Edit files',toolbar).onclick=()=>{reset();$('run').focus()}
  node('button','Start over',toolbar).onclick=()=>{page(compare);window.scrollTo(0,0)}
  const row=node('div','',panel,'row reportHead')
  const title=node('div','',row)
  const issues=compare?Object.entries(r).filter(([k])=>k.startsWith('unrecognized_')).flatMap(([k,v])=>v.map(name=>k.slice(13).replaceAll('_',' ')+' · '+name)):[...r.warnings]
  if(!compare&&!r.amounts_match)issues.unshift('Amounts changed. Check totals before uploading to the ERP.')
  node('h2',compare?'Comparison complete':r.amounts_match?'Fee totals match':'Check fee totals',title,!compare&&!r.amounts_match?'alert':'')
  node('p',compare?files.map(f=>f.name).join(' / '):files[0].name+' / '+r.source_sheet_name,title)
  const link=node('a',compare?'Download unmatched rows ↓':'Download cleaned file ↓',row,'primary')
  link.href=url=URL.createObjectURL(new Blob([bytes],{type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}))
  link.download=files[0].name.slice(0,-5)+(compare?'_unmatched':'_cleaned')+'.xlsx'
  const metrics=node('div','',panel,'metrics')
  const format=value=>String(value).replace(/^(-?)(\d+)(.*)$/,(_,sign,whole,rest)=>sign+BigInt(whole).toLocaleString('en-IN')+rest)
  for(const [key,val] of (compare?[['Main rows',r.total_main_rows],['Matches removed',r.matched_rows_removed],['Remaining',r.remaining_rows]]:[
    ['Cleaned rows',r.rows_after],['Students',r.unique_students_after],['Original total',r.total_amount_before_str],['Cleaned total',r.total_amount_after_str]])){
    const card=node('div','',metrics)
    node('span',key,card)
    node('strong',format(val),card)
  }
  const tabs=node('div','',panel,'tabs')
  const content=node('div','',panel)
  function tab(label){
    const btn=node('button',label,tabs)
    const body=node('div','',content)
    btn.onclick=()=>{
      for(const b of tabs.children)b.setAttribute('aria-pressed',btn===b)
      for(const child of content.children)child.hidden=child!==body
    }
    return [btn,body]
  }
  const [view,preview]=tab('Preview')
  const [warn,list]=tab((compare?'Unrecognized':'Warnings')+' ('+issues.length+')')
  if(issues.length)warn.className='alert'
  for(const issue of issues.length?issues:['Nothing to flag.'])node('p',issue,list,'issue')
  if(!compare){
    const [,details]=tab('Changes')
    for(const [key,value] of [
      ['Source sheet',r.source_sheet_name],['Rows',r.rows_before+' → '+r.rows_after],
      ['Students',r.unique_students_before+' → '+r.unique_students_after],
      ['Empty rows removed',r.blank_rows_removed],['Ranges unmerged',r.merged_ranges_unmerged],
      ['Fee names updated',r.fee_head_changed_count]
    ]){
      const line=node('div','',details,'entry')
      node('span',key,line)
      node('strong',value,line)
    }
  }
  const rows=r.preview_rows
  if(rows.length){
    const tools=node('div','',preview,'row filters')
    const count=node('span','',tools)
    const search=node('input','',tools)
    search.type='search'
    search.placeholder='Search preview…'
    search.setAttribute('aria-label','Search preview')
    const table=node('table','',node('div','',preview,'scroll'))
    const keys=Object.keys(rows[0])
    const header=node('tr','',node('thead','',table))
    keys.forEach(k=>node('th',k,header))
    const body=node('tbody','',table)
    const total=compare?r.remaining_rows:r.rows_after
    const empty=node('p','No preview rows match this search.',preview)
    search.oninput=()=>{
      body.replaceChildren()
      const q=search.value.trim().toLowerCase()
      const visible=rows.filter(item=>Object.values(item).some(v=>String(v??'').toLowerCase().includes(q)))
      count.textContent=q?visible.length+' of '+rows.length+' preview rows':'Showing '+rows.length+' of '+format(total)+' rows'
      empty.hidden=visible.length>0
      for(const item of visible){
        const tr=node('tr','',body)
        keys.forEach(k=>node('td',item[k]??'',tr))
      }
    }
    search.oninput()
  }else node('p',compare?'All Main rows matched.':'No rows to preview.',preview)
  if(issues.length)warn.click()
  else view.click()
  window.scrollTo(0,0)
  panel.focus({preventScroll:true})
}
page(false)



