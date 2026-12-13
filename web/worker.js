// The worker owns the interpreter. Only application assets are fetched.
async function init(){
  importScripts('pyodide.js')
  const py=await loadPyodide()
  async function asset(name){
    const r=await fetch(name)
    if(!r.ok) throw Error('Missing '+name)
    return new Uint8Array(await r.arrayBuffer())
  }
  py.FS.mkdir('core')
  await Promise.all(['__init__','cleaner','validators','fee_compare_logic'].map(async name=>{
    const file='core/'+name+'.py'
    py.FS.writeFile(file,await asset(file))
  }))
  for(const pkg of ['et_xmlfile-2.0.0-py3-none-any','openpyxl-3.1.5-py2.py3-none-any'])
    py.unpackArchive(await asset(pkg+'.zip'),'zip')
  py.runPython(new TextDecoder().decode(await asset('bridge.py')))
  return py
}
const engine=init()
engine.catch(()=>{})
onmessage=async ({data})=>{
  let py
  try{
    py=await engine
    py.globals.set('job',data)
    const report=JSON.parse(py.runPython('process(job)'))
    if(report.choices) return postMessage({report})
    const output=py.globals.get('output')
    const bytes=output.toJs()
    output.destroy()
    postMessage({report,bytes},[bytes.buffer])
  }catch(err){
    postMessage({error:py?String(err.message).trim().split('\n').pop():'Could not load the Excel tools. Reload the page and try again.'})
  }finally{
    if(py) py.runPython('job = output = None; gc.collect()')
  }
}
