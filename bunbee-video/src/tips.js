// node src/tips.js screens DIR | node src/tips.js TIP story|square RENDER.png OUT.png
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path'),root=path.join(__dirname,'..');
const A=process.argv.slice(2),rend=A[2]||'';
(async()=>{const srv=http.createServer((q,r)=>{const u=q.url.split('?')[0],f=u=='/r.png'?rend:u=='/r.json'?rend.slice(0,-4)+'.json':path.join(root,u);fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':f.endsWith('.html')?'text/html':'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const br=await chromium.launch(),p=await br.newPage();p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/src/comp.html`);await p.evaluate(()=>Promise.all([500,600,700].map(w=>document.fonts.load(w+' 40px Fr'))));
const w=(f,d)=>fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'));
if(A[0]=='screens'){fs.mkdirSync(A[1],{recursive:true});for(const i of[1,2,3])w(`${A[1]}/scr${i}.png`,await p.evaluate(i=>{
 if(i==1)drawUI('F',0);if(i==3)drawUI('K',2.54);
 if(i==2){cv.width=W;cv.height=H;uibg('#4a1f48','#171238');tx('Mobile data',44,170,70,'#fff',700);tx('Background data',46,.215*H,46,'#ffc4d8',600);
  [['msg','Messages'],['game','Games'],['photo','Photos'],['video','Videos']].forEach(([a,n],i)=>{const y=(.325+.15*i)*H,off=i?1:0;row(y,176,i==3?'#ffffff30':'#ffffff16');app(a,100,y,96,off);tx(n,166,y-24,47,off?'#cdc8de':'#fff',600);tx(off?'OFF':'ON',166,y+36,38,off?'#c9c2dc':'#7cc0ff',700);toggle(.80*W,y,1-off,140)});status(0)}
 return cv.toDataURL('image/png')},i))}
else w(A[3],await p.evaluate(async([tip,fmt])=>{
 const K=2,SQ=fmt=='square',HT=SQ?1080:1920,v=HT/1920;cv.width=1080*K;cv.height=HT*K;X.scale(K,K);X.imageSmoothingQuality='high';
 const im=await createImageBitmap(await(await fetch('/r.png')).blob()),pos=await(await fetch('/r.json')).json();
 const PL={1:['#1c3a86','#27336f','#3a2c66','#0f1742','#d0688f','#3f8cff'],2:['#8a3a60','#6d2f62','#35306f','#141a48','#ff86b0','#4a6cf0'],3:['#111a4a','#1b2258','#3a2a62','#0b1236','#d95f92','#3568e8']}[tip];
 const g=X.createLinearGradient(120,0,960,HT);[0,.36,.7,1].forEach((s,i)=>g.addColorStop(s,PL[i]));X.fillStyle=g;X.fillRect(0,0,1080,HT);
 glow(110,1230*v,800,PL[4],.40);glow(980,800*v,800,PL[5],.40);glow(540,SQ?560:960,SQ?500:620,'#ffd2b8',.22);
 X.lineWidth=2.5;(SQ?[[60,250,46],[1025,220,42],[1010,600,54],[62,640,46],[120,1000,54],[965,1000,48]]:[[80,440,50],[1005,430,44],[1015,1330,62],[66,1360,50],[120,1790,58],[965,1800,48],[60,90,58],[1010,120,50]]).forEach(([x,y,r])=>{X.strokeStyle='rgba(255,255,255,.10)';X.beginPath();for(let q=0;q<6;q++)X.lineTo(x+Math.cos(q*1.0472+.5236)*r,y+Math.sin(q*1.0472+.5236)*r);X.closePath();X.stroke()});
 for(let i=0;i<30;i++){X.globalAlpha=.18+.2*((i*7)%5)/5;glow((i*197.3+40)%1080,(i*331.7+90)%HT,(3+i%4*2)*4,i%3?'#ffd98a':'#9cc4ff',.9)}X.globalAlpha=1;
 const u=SQ?.70:1;
 if(pos.wifi){glow(...pos.wifi,330*u,'#3f9cff',.95);glow(...pos.wifi,170*u,'#a9dcff',.6);for(let i=0;i<3;i++){X.strokeStyle=`rgba(150,205,255,${.28-.08*i})`;X.lineWidth=3;X.beginPath();X.arc(...pos.wifi,(150+i*38)*u,0,7);X.stroke()}}
 for(const[n,c]of[['on0','#ff5d8f'],['on1','#a06bff'],['on2','#ffb23e']])if(pos[n])glow(...pos[n],160*u+20,c,.6);
 X.save();X.translate(520,SQ?868:1462);X.scale(1,.16);glow(0,0,SQ?230:320,'#050820',.75);X.restore();
 X.drawImage(im,0,0,1080,HT);
 const line=(y,sz,parts,w=700)=>{F(sz,w);const s=parts.map(p=>p[0]).join('');let x=540-X.measureText(s).width/2;X.save();X.shadowColor='rgba(8,8,36,.6)';X.shadowBlur=24*K;X.shadowOffsetY=5*K;for(const[t,c]of parts){tx(t,x,y,sz,c,w);F(sz,w);x+=X.measureText(t).width}X.restore()};
 const pl=(s,x,y,sz,c1,c2,tc,w=700,px=.75)=>{F(sz,w);const W0=X.measureText(s).width+sz*px*2,h=sz*1.6;X.save();X.shadowColor=c2+'88';X.shadowBlur=30*K;const g=X.createLinearGradient(0,y-h/2,0,y+h/2);g.addColorStop(0,c1);g.addColorStop(1,c2);rr(x-W0/2,y-h/2,W0,h,h/2);X.fillStyle=g;X.fill();X.restore();tx(s,x,y+sz*.04,sz,tc,w,'center');return[W0,h]};
 const TT={1:[[['Use ','#fff'],['trusted Wi-Fi',GOLD]],[['whenever possible.','#fff']]],2:[[['Turn off unnecessary','#fff']],[['background data.',GOLD]]],3:[[['Stream videos in','#fff']],[['lower quality.',GOLD]]]}[tip];
 if(SQ){pl('TIP '+tip,540,66,50,'#ffdf7a','#f9b52e','#101a44');line(152,56,[...TT[0],[' ','#fff'],...TT[1]])}
 else{pl('TIP '+tip,540,160,82,'#ffdf7a','#f9b52e','#101a44');line(300,98,TT[0]);line(408,98,TT[1])}
 const badge=(x,y,r,c,f)=>{X.save();X.shadowColor='#0008';X.shadowBlur=12*K;X.fillStyle=c;X.beginPath();X.arc(x,y,r,0,7);X.fill();X.restore();X.strokeStyle=X.fillStyle='#fff';X.lineCap=X.lineJoin='round';f(x,y,r)};
 if(tip==2){const d=SQ?58:66;for(let i=0;i<3;i++){let[x,y]=pos['on'+i];badge(x+d*.95,y-d*.95,24,'#ff3f63',(x,y,r)=>{X.lineWidth=4.5;for(const s of[-1,1]){const a=x+s*7;X.beginPath();X.moveTo(a,y+10);X.lineTo(a,y-10);X.moveTo(a-5,y+s*5);X.lineTo(a,y+s*10);X.lineTo(a+5,y+s*5);X.stroke()}});
  [x,y]=pos['off'+i];badge(x-d*.95,y-d*.95,24,'#7b81a3',(x,y)=>{X.lineWidth=6;X.beginPath();X.moveTo(x-6,y-8);X.lineTo(x-6,y+8);X.moveTo(x+6,y-8);X.lineTo(x+6,y+8);X.stroke()})}
  const y=pos.on0[1]-(SQ?112:120);pl('ON',pos.on0[0],y,SQ?32:38,'#59b4ff','#2f7df0','#fff');pl('OFF',pos.off0[0],y,SQ?32:38,'#7c82a6','#565b7a','#fff')}
 if(tip==3){const x=SQ?835:890,y=SQ?258:560,s=SQ?40:48,g=SQ?112:138;const[w0]=pl('1080p',x,y,s,'#ff6d8e','#d23a5f','#fff');X.save();X.strokeStyle='#fff';X.lineWidth=SQ?7:8;X.lineCap=X.lineJoin='round';const a=y+s*1.12,b=y+g-s*1.12;X.beginPath();X.moveTo(x,a);X.lineTo(x,b);X.moveTo(x-12,b-12);X.lineTo(x,b);X.lineTo(x+12,b-12);X.stroke();X.restore();pl('480p',x,y+g,s*1.12,'#4fe0ae','#1fa67f','#fff')}
 line(SQ?918:1556,SQ?40:62,[['Bee Smart. ',GOLD],['Stay Connected.','#fff']],600);
 const q=SQ?.62:.94;X.save();X.translate(540,SQ?1006:1700);X.scale(q,q);F(70,700);const wa=X.measureText('BUNBEE.CO').width;F(60,600);const wb=X.measureText('Click & Pay').width,w=wa+wb+134;X.save();X.shadowColor='#ffc83d66';X.shadowBlur=44*K;rr(-w/2,-66,w,132,66);X.fillStyle='#0f1846';X.fill();X.restore();X.strokeStyle=GOLD;X.lineWidth=4;rr(-w/2,-66,w,132,66);X.stroke();tx('BUNBEE.CO',-w/2+55,2,70,GOLD,700);tx('Click & Pay',-w/2+79+wa,3,60,'#fff',600);X.restore();
 if(!noise)mkNoise();X.globalCompositeOperation='overlay';for(let i=0;i<5;i++)for(let j=0;j<8;j++)X.drawImage(noise,i*256,j*256);X.globalCompositeOperation='source-over';
 return cv.toDataURL('image/png')},[+A[0],A[1]]));await br.close();srv.close()})();
