// node src/poster.js screen OUT.png | node src/poster.js poster|square RENDER.png OUT.png
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path'),root=path.join(__dirname,'..');
const [,,mode,a,b]=process.argv;
(async()=>{const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0],f=u=='/r.png'?a:u=='/r.json'?a.slice(0,-4)+'.json':path.join(root,u);fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':f.endsWith('.html')?'text/html':'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const br=await chromium.launch(),p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/src/comp.html`);await p.evaluate(()=>Promise.all([500,600,700].map(w=>document.fonts.load(w+' 40px Fr'))));
const d=await p.evaluate(async m=>{
 if(m=='screen'){cv.width=W;cv.height=H;uibg('#3a2a72','#101a4a');status(1);
  X.save();X.shadowColor='#58a8ff';X.shadowBlur=60;X.lineWidth=30;X.lineCap='round';X.strokeStyle='#ffffff22';X.beginPath();X.arc(W/2,400,205,0,7);X.stroke();X.strokeStyle=GOLD;X.shadowColor=GOLD;X.beginPath();X.arc(W/2,400,205,-Math.PI/2,Math.PI*.95);X.stroke();X.shadowColor='#58a8ff';wifi(W/2,385,190,'#fff');X.restore();
  ['data','set','video'].forEach((k,i)=>{const y=770+i*180;row(y,150);app(k,112,y,100);X.fillStyle='#ffffff40';rr(190,y-13,190,26,13);X.fill();toggle(526,y,i==1?0:1,120)});return cv.toDataURL('image/png')}
 const K=2,SQ=m=='square',HT=SQ?1080:1920,v=HT/1920;cv.width=1080*K;cv.height=HT*K;X.scale(K,K);X.imageSmoothingQuality='high';
 const im=await createImageBitmap(await(await fetch('/r.png')).blob()),pos=await(await fetch('/r.json')).json();
 let g=X.createLinearGradient(120,0,960,HT);[[0,'#8a3f62'],[.34,'#5a3270'],[.68,'#22306f'],[1,'#0d1640']].forEach(s=>g.addColorStop(...s));X.fillStyle=g;X.fillRect(0,0,1080,HT);
 glow(120,1180*v,800,'#d0688f',.42);glow(980,820*v,800,'#3f6ce0',.42);glow(540,SQ?600:1010,SQ?520:640,'#ffd2b8',.26);
 X.lineWidth=2.5;(SQ?[[60,330,50],[1025,300,44],[1000,640,56],[70,650,46],[130,1010,54],[960,1020,48]]:[[95,560,54],[985,520,44],[1010,1290,66],[70,1300,50],[200,1800,58],[905,1790,48],[60,90,60],[1010,130,50]]).forEach(([x,y,r])=>{X.strokeStyle='rgba(255,255,255,.10)';X.beginPath();for(let q=0;q<6;q++)X.lineTo(x+Math.cos(q*1.0472+.5236)*r,y+Math.sin(q*1.0472+.5236)*r);X.closePath();X.stroke()});
 for(let i=0;i<30;i++){X.globalAlpha=.18+.2*((i*7)%5)/5;glow((i*197.3+40)%1080,(i*331.7+90)%HT,(3+i%4*2)*4,i%3?'#ffd98a':'#9cc4ff',.9)}X.globalAlpha=1;
 const C={wifi:'#4aa2ff',data:'#3fd9b0',set:'#a58bff',video:'#ff6f9f'};for(const k in pos)glow(...pos[k],SQ?180:215,C[k],.55);
 X.save();X.translate(540,SQ?930:1575);X.scale(1,.16);glow(0,0,SQ?240:330,'#050820',.75);X.restore();
 X.drawImage(im,0,0,1080,HT);
 const line=(s,y,sz,parts,w=700)=>{F(sz,w);let x=540-X.measureText(s).width/2;X.save();X.shadowColor='rgba(8,8,36,.6)';X.shadowBlur=26*K;X.shadowOffsetY=6*K;for(const[t,c]of parts){F(sz,w);tx(t,x,y,sz,c,w);x+=X.measureText(t).width}X.restore()};
 if(SQ){line('3 Tips to Save Mobile Data',92,80,[['3 Tips',GOLD],[' to Save ','#fff'],['Mobile Data',GOLD]]);line('Simple ways to save your internet usage',162,40,[['Simple ways to save your internet usage','#fff']],500)}
 else{line('3 Tips to Save',186,136,[['3 Tips',GOLD],[' to Save','#fff']]);line('Mobile Data',324,136,[['Mobile Data',GOLD]]);
 line('Simple ways to save your internet usage',436,46,[['Simple ways to save your internet usage','#fff']],500)}
 const q=SQ?.72:1;X.save();X.translate(540,SQ?1000:1706);X.scale(q,q);X.translate(-540,-1706);F(70,700);const wa=X.measureText('BUNBEE.CO').width;F(60,600);const wb=X.measureText('Click & Pay').width,w=wa+wb+24+110,y=1706;X.save();X.shadowColor='#ffc83d66';X.shadowBlur=44*K;rr(540-w/2,y-66,w,132,66);X.fillStyle='#0f1846';X.fill();X.restore();X.strokeStyle=GOLD;X.lineWidth=4;rr(540-w/2,y-66,w,132,66);X.stroke();tx('BUNBEE.CO',540-w/2+55,y+2,70,GOLD,700);tx('Click & Pay',540-w/2+55+wa+24,y+3,60,'#fff',600);X.restore();
 if(!noise)mkNoise();X.globalCompositeOperation='overlay';for(let i=0;i<5;i++)for(let j=0;j<8;j++)X.drawImage(noise,i*256,j*256);X.globalCompositeOperation='source-over';
 return cv.toDataURL('image/png')},mode);
fs.writeFileSync(mode=='screen'?a:b,Buffer.from(d.split(',')[1],'base64'));await br.close();srv.close()})();
