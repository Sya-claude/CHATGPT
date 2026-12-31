// node render.js frames OUTDIR FIRST LAST [FPS]   |   node render.js still OUT.jpg T [T...]
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..'),MT={'.js':'text/javascript','.html':'text/html','.png':'image/png','.webp':'image/webp','.woff2':'font/woff2'};
(async()=>{const[mode,out,...a]=process.argv.slice(2),n=a.map(Number);
const s=http.createServer((q,r)=>{const f=path.normalize(path.join(root,decodeURIComponent(q.url.split('?')[0])));if(!f.startsWith(root)){r.statusCode=403;return r.end()}fs.readFile(f,(e,b)=>{if(e){r.statusCode=404;return r.end()}r.setHeader('content-type',MT[path.extname(f)]||'application/octet-stream');r.end(b)})}).listen(0,'127.0.0.1');
await new Promise(y=>s.on('listening',y));
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>{console.error('ERR',e.message);process.exitCode=1});p.on('response',r=>r.status()>399&&!r.url().includes('favicon')&&console.error(r.status(),r.url()));
await p.goto(`http://127.0.0.1:${s.address().port}/website/index.html?r`);await p.waitForFunction('window.ready',{timeout:60000});
const shot=(t,f)=>p.evaluate(t=>seek(t),t).then(()=>p.screenshot({path:f,type:'jpeg',quality:97}));
if(mode=='still')for(const t of n)await shot(t,out.replace('.jpg',`_${t.toFixed(2)}.jpg`));
else{const fps=n[2]||30;for(let i=n[0];i<=n[1];i++)await shot(i/fps,path.join(out,String(i).padStart(5,'0')+'.jpg'))}
await b.close();s.close()})();
