// node shoot.js ui|comp OUT RENDERDIR(served as /r) part n [frames csv]
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
const [,,mode,out,rdir,part,n,only]=process.argv,root=path.join(__dirname,'..');
const SH=[['A',0,3.6],['B',3.6,6.4],['C',6.4,10],['D',10,12.8],['E',12.8,17.6],['F',17.6,23],['G',23,27],['H',27,31.6],['I',31.6,36],['J',36,39.4],['K',39.4,44.6],['L',44.6,49],['M',49,55.6],['N',55.6,60]];
(async()=>{fs.mkdirSync(out,{recursive:true});
const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0],f=u.startsWith('/r/')?path.join(rdir,u.slice(3)):path.join(root,u);fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':f.endsWith('.html')?'text/html':f.endsWith('.json')?'application/json':f.endsWith('.png')?'image/png':'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const b=await chromium.launch(),p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/src/comp.html`);await p.evaluate(()=>Promise.all(['500 40px Fr','600 40px Fr','700 40px Fr'].map(f=>document.fonts.load(f))));
const save=(f,d)=>{fs.writeFileSync(f+'.tmp',Buffer.from(d.split(',')[1],'base64'));fs.renameSync(f+'.tmp',f)};
const sel=only&&only.split(',');let c=0;
if(mode=='ui'){for(const[s,a,e]of SH)for(let i=Math.round(a*30);i<Math.round(e*30)+(e<60?8:0);i++){if(sel&&!sel.includes(s+i))continue;if(c++%n!=part)continue;save(`${out}/${s}${String(i).padStart(4,'0')}.jpg`,await p.evaluate(([s,t])=>drawUI(s,t),[s,i/30-a]))}}
else for(let i=0;i<1800;i++){if(sel&&!sel.includes(String(i)))continue;if(c++%n!=part)continue;const f=`${out}/f${String(i).padStart(4,'0')}.jpg`;if(fs.existsSync(f)&&!sel)continue;save(f,await p.evaluate(([i])=>drawFrame(i,'/r'),[i]))}
await b.close();srv.close()})().catch(e=>{console.error(e);process.exit(1)});
