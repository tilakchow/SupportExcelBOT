import { mkdirSync, copyFileSync } from 'node:fs'
const copy=(from,to=from)=>copyFileSync(from,'dist/'+to)
mkdirSync('dist/core',{recursive:true})
for(const file of ['index.html','style.css','app.js','sheets.svg','sample.xlsx','main.xlsx','sorted.xlsx','worker.js','bridge.py']) copy(file)
for(const file of ['__init__','cleaner','validators','fee_compare_logic']) copy('../core/'+file+'.py','core/'+file+'.py')
for(const file of ['pyodide.js','pyodide.asm.js','pyodide.asm.wasm','pyodide-lock.json','python_stdlib.zip']) copy('node_modules/pyodide/'+file,file)
for(const name of ['openpyxl-3.1.5-py2.py3-none-any','et_xmlfile-2.0.0-py3-none-any']) copy('wheels/'+name+'.whl',name+'.zip')
copy('node_modules/@fontsource-variable/dm-sans/files/dm-sans-latin-wght-normal.woff2','dm.woff2')
copy('node_modules/@fontsource-variable/dm-sans/LICENSE','font-license.txt')
