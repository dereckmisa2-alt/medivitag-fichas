const {chromium}=require('playwright');
const base=process.argv[2]||'http://localhost:8766/';
(async()=>{
 const b=await chromium.launch(); const res=[]; const ok=(n,c,info='')=>res.push([c?'PASS':'FAIL',n,info]);
 const data=await (await fetch(base+'fichas.json')).json().catch(()=>null);
 ok('JSON válido',!!data);
 const req=['id','nombre','grupo','lote','caducidad','rango','uso','a_quien','no_aplicar','cuando','cuidados','actualizado'];
 for(const f of data.fichas){const miss=req.filter(k=>!(k in f)); ok('Campos completos '+f.id,miss.length===0,miss.join(','));}
 ok('IDs únicos',new Set(data.fichas.map(f=>f.id)).size===data.fichas.length);
 const ids=['insulina-rapida','insulina-nph','insulina-prolongada','vacuna-influenza','vacuna-hepatitis-b','vacuna-td','vacuna-srp','vacuna-neumococo','vacuna-vph'];
 ok('IDs de los QR siguen existiendo',ids.every(i=>data.fichas.some(f=>f.id===i)));
 for(const scheme of ['light','dark']){
  const ctx=await b.newContext({viewport:{width:360,height:740},colorScheme:scheme}); const p=await ctx.newPage();
  const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  for(const f of data.fichas){
   await p.goto(base+f.id+'/'); await p.waitForSelector('h1');
   const r=await p.evaluate(()=>({h1:document.querySelector('h1').textContent,ov:document.documentElement.scrollWidth>innerWidth,
     txt:document.body.innerText,
     small:[...document.querySelectorAll('body *')].filter(e=>[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<12).length,
     tap:[...document.querySelectorAll('a,button')].filter(e=>{const b=e.getBoundingClientRect();return b.width&&b.height<24}).length}));
   if(scheme==='light'){
    ok('Ficha abre '+f.id, r.h1===f.nombre, r.h1);
    ok('Lote/caducidad visibles '+f.id, r.txt.includes('000')&&/A determinar/i.test(r.txt));
    ok('BORRADOR visible '+f.id, /BORRADOR/.test(r.txt));
    ok('Contacto visible '+f.id, r.txt.includes('627 150 6078'));
    ok('Enlace a página principal '+f.id, await p.$('a[href="https://dereckmisa2-alt.github.io/medivitag/"]')!==null);
    ok('Enlace al manual '+f.id, await p.$('a[href$="manual-medivitag.pdf"]')!==null);
    ok('Sin texto <12px '+f.id, r.small===0, r.small);
    ok('Enlaces táctiles >=24px '+f.id, r.tap===0, r.tap);
   }
   ok(`Sin scroll horizontal (${scheme}) ${f.id}`, !r.ov);
  }
  ok('Sin errores JS ('+scheme+')',errs.length===0,errs.join('|'));
  await ctx.close();
 }
 const ctx=await b.newContext({viewport:{width:360,height:740}}); const p=await ctx.newPage();
 await p.goto(base); await p.waitForTimeout(300); ok('Lista muestra 9 fichas',(await p.$$('.list a')).length===data.fichas.length);
 await p.goto(base+'?m=no-existe'); await p.waitForTimeout(300); ok('ID inválido muestra la lista',(await p.$$('.list a')).length===data.fichas.length);
 await p.goto(base+'?m=vacuna-td'); await p.waitForSelector('h1'); ok('QR viejo (?m=) lleva a la ficha',/vacuna-td\/$/.test(p.url())&&(await p.textContent('h1')).includes('tétanos'));
 const nj=await b.newContext({javaScriptEnabled:false}); const q=await nj.newPage();
 for(const f of data.fichas){await q.goto(base+f.id+'/'); ok('Sin JavaScript abre '+f.id,(await q.textContent('h1'))===f.nombre);}
 await q.route('**/*.json',r=>r.abort()); await q.goto(base+'vacuna-srp/'); ok('No depende de fichas.json',(await q.textContent('h1')).includes('SRP'));
 await nj.close();
 await p.goto(base+'insulina-rapida/'); await p.waitForSelector('h1');
 const a=await p.evaluate(()=>({lang:document.documentElement.lang,h1s:document.querySelectorAll('h1').length,theme:!!document.querySelector('meta[name=theme-color]'),icon:!!document.querySelector('link[rel~=icon]'),noscript:!!document.querySelector('noscript'),
   print:[...document.styleSheets].some(s=>[...s.cssRules].some(r=>r.media&&/print/.test(r.media.mediaText))),
   check:(()=>{const el=document.querySelector('[data-revisar]');return el?el.getBoundingClientRect().top:9e9})(),
   nav:!!document.querySelector('nav a[href^="#"]')}));
 ok('lang=es',a.lang==='es'); ok('Un solo h1',a.h1s===1); ok('theme-color',a.theme); ok('Icono',a.icon); ok('Estilos de impresión',a.print);
 ok('Revisión rápida de la etiqueta en la primera pantalla',a.check<740, Math.round(a.check)+'px');
 ok('Índice para saltar a secciones',a.nav);
 const html=await (await fetch(base+'insulina-rapida/')).text(); ok('Página < 60 KB',html.length<60000, html.length);
 await b.close();
 const pass=res.filter(r=>r[0]=='PASS').length; res.filter(r=>r[0]=='FAIL').forEach(r=>console.log(r.join(' | ')));
 console.log(`PUNTAJE ${pass}/${res.length} = ${(pass/res.length*10).toFixed(1)}/10`);
})();
