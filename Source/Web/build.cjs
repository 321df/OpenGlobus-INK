'use strict'
const fs = require('fs'), path=require('path'), es=require('esbuild')
const out=path.resolve(__dirname,'../../Viewer')
fs.mkdirSync(path.join(out,'data'),{recursive:true})
fs.copyFileSync(path.join(__dirname,'fixtures/landing.js'),path.join(out,'data/landing.js'))
es.buildSync({entryPoints:[path.join(__dirname,'index.js')],outfile:path.join(out,'app.js'),bundle:true,minify:true,
  legalComments:'inline',target:['chrome108','firefox122','safari17'],charset:'utf8',
  nodePaths:(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean),
  logLevel:'info'})
es.buildSync({entryPoints:[path.join(__dirname,'lab.js')],outfile:path.join(out,'bench.js'),bundle:true,minify:true,
  legalComments:'inline',target:['chrome108','firefox122','safari17'],charset:'utf8',
  nodePaths:(process.env.NODE_PATH||'').split(path.delimiter).filter(Boolean),logLevel:'info'})
for(let name of ['index.html','app.css','bench.html','bench.css'])fs.copyFileSync(path.join(__dirname,name),path.join(out,name))
fs.copyFileSync(path.resolve(path.dirname(require.resolve('three')),'../LICENSE'),path.join(out,'THREE-LICENSE.txt'))
