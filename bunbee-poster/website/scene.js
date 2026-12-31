// Bunbee.co Click & Pay - one continuous 3D flight. seek(t) draws the frame at t seconds.
import * as T from 'three';import {RoomEnvironment} from './vendor/RoomEnvironment.js';
const W=1080,H=1920,$=i=>document.getElementById(i),A='../services/assets/';
export const DUR=39.6;
// scene cuts (s): problem, brand, telco, bills, no-hassle, wallets, steps, end
const CUT=[0,3.6,7.2,13.2,20.4,24,27.6,34.8,DUR],GAP=62;
const cl=x=>Math.max(0,Math.min(1,x)),ss=(a,b,t)=>{t=cl((t-a)/(b-a));return t*t*(3-2*t)},eo=x=>1-(1-cl(x))**3,mix=(a,b,k)=>a+(b-a)*k;
const back=x=>{x=cl(x);return 1+2.2*(x-1)**3+1.2*(x-1)**2},R=(s=>()=>(s=s*16807%2147483647)/2147483647)(77);
const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H,false);r.toneMapping=T.NoToneMapping;
const S=new T.Scene(),cam=new T.PerspectiveCamera(32,W/H,.1,260);
S.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.75;
const key=new T.DirectionalLight(0xfff2ea,2.1);S.add(key,key.target);const rim=new T.DirectionalLight(0xff9ad0,1.6);S.add(rim,rim.target);S.add(new T.AmbientLight(0xffffff,.55));
const load=u=>new T.TextureLoader().loadAsync(u).then(t=>{t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t});
const img=u=>new Promise((y,n)=>{const i=new Image;i.onload=()=>y(i);i.onerror=n;i.src=u});
const NAMES='celcom digi umobile tunetalk unifi yes tnb indah las sarawak sesb satu kelantan kuching drop mbas mpkb mppd mpsj sepang'.split(' ');
const L={};let bee=[],cloud=[],heart,coinT,avatar,bub=[];
await Promise.all([...NAMES.map(n=>load(`logos/${n}.png`).then(t=>L[n]=t)),
 Promise.all([...Array(60)].map((_,i)=>load(A+`cp/bee${String(i).padStart(2,'0')}.webp`))).then(x=>bee=x),
 load(A+'cp/cloud1.webp').then(t=>cloud[0]=t),load(A+'cp/cloud4.webp').then(t=>cloud[1]=t),load(A+'cp/heart.webp').then(t=>heart=t),img(A+'cp/avatar.png').then(t=>avatar=t),
 Promise.all([...Array(9)].map((_,i)=>img(`chat/a${i+1}.png`))).then(x=>bub=x),
 ...['600 40px Fr','400 90px Dm','400 40px Inter','600 40px Inter'].map(f=>document.fonts.load(f)),$('logo').decode()]);

// ---------- sky: soft mesh gradient, one palette per scene
const PAL=[['#1d1036','#4a2470','#a8477f'],['#ffd3e4','#e9d3ff','#bfe3ff'],['#cfe6ff','#e6d6ff','#ffc9de'],['#ffe3b8','#ffd0d8','#e2d2ff'],['#ffc6db','#f3d3ff','#cbe2ff'],['#d5ccff','#ffd1e6','#ffe6c2'],['#c6e6ff','#ecdaff','#ffcfe1'],['#ffd0e2','#ffe0cf','#e6d3ff'],['#1d1036','#4a2470','#a8477f']].map(p=>p.map(c=>new T.Color(c)));
const skyU={a:{value:new T.Color},b:{value:new T.Color},c:{value:new T.Color},t:{value:0},g:{value:0}};
const sky=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:skyU,depthTest:false,depthWrite:false,vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,1.,1.);}',
fragmentShader:`varying vec2 v;uniform vec3 a,b,c;uniform float t,g;
void main(){vec2 p=v;p.x+=.13*sin(p.y*4.+t*.5);p.y+=.08*sin(p.x*5.-t*.4);
vec3 k=mix(c,b,smoothstep(0.,.55,p.y));k=mix(k,a,smoothstep(.45,1.,p.y));
float d=length((v-vec2(.5+.25*sin(t*.35),.55+.12*cos(t*.3)))*vec2(1.,1.7));k=mix(k,vec3(1.),g*exp(-d*d*7.));
float an=atan(v.y-.52,(v.x-.5)*.56);k+=g*.05*smoothstep(.2,1.,sin(an*14.+t*.25))*smoothstep(.05,.7,length(v-vec2(.5,.52)));
float n=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);k+=(n-.5)/160.;gl_FragColor=vec4(k,1.);
#include <colorspace_fragment>
}`}));sky.frustumCulled=false;sky.renderOrder=-10;S.add(sky);

// ---------- helpers
const G=CUT.slice(0,8).map((_,i)=>{const g=new T.Group();g.position.z=-GAP*i;S.add(g);return g});
const sprite=(tex,h,o={})=>{const m=new T.Sprite(new T.SpriteMaterial({map:tex,transparent:true,depthWrite:false,...o})),a=tex?tex.image.width/tex.image.height:1;m.scale.set(h*a,h,1);m.userData.h=h;m.userData.a=a;return m};
const hexShape=q=>{const s=new T.Shape();for(let i=0;i<6;i++){const a=i*Math.PI/3,b=a+Math.PI/3,k=.1,x=Math.cos(a)*q,y=Math.sin(a)*q,X=Math.cos(b)*q,Y=Math.sin(b)*q,px=Math.cos(a-Math.PI/3)*q,py=Math.sin(a-Math.PI/3)*q;
 const p=[mix(x,px,k),mix(y,py,k)],n=[mix(x,X,k),mix(y,Y,k)];i?s.lineTo(...p):s.moveTo(...p);s.quadraticCurveTo(x,y,...n)}s.closePath();return s};
const hexG=(q,d,b)=>{const g=new T.ExtrudeGeometry(hexShape(q-b),{depth:d,bevelSize:b,bevelThickness:b,bevelSegments:7,curveSegments:8});g.translate(0,0,-d/2);return g};
const gold=new T.MeshPhysicalMaterial({color:0xffb11f,roughness:.2,metalness:.25,clearcoat:1,clearcoatRoughness:.12}),white=new T.MeshPhysicalMaterial({color:0xffffff,roughness:.32,clearcoat:.7,emissive:0xffffff,emissiveIntensity:.12}),
 honey=new T.MeshPhysicalMaterial({color:0xffa51a,roughness:.1,clearcoat:1,transparent:true,opacity:.86,emissive:0xff8a00,emissiveIntensity:.18});
const hOut=hexG(1,.24,.08),hIn=hexG(.875,.4,.05),hBack=hexG(.7,.42,.05);
const shT=(()=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d'),g=x.createRadialGradient(128,128,20,128,128,126);g.addColorStop(0,'rgba(120,40,100,.5)');g.addColorStop(.55,'rgba(120,40,100,.22)');g.addColorStop(1,'rgba(120,40,100,0)');x.fillStyle=g;x.fillRect(0,0,256,256);return new T.CanvasTexture(c)})();
const spark=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),g=x.createRadialGradient(64,64,0,64,64,62);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.18,'rgba(255,255,255,.75)');g.addColorStop(.5,'rgba(255,240,250,.18)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new T.CanvasTexture(c)})();
function tile(logo){const g=new T.Group(),q=new T.Group();g.add(q);q.add(new T.Mesh(hOut,gold),new T.Mesh(hIn,white));
 if(logo){const t=L[logo],a=t.image.width/t.image.height,k=Math.min(1.36/a,1.06/1,Math.sqrt(1.02/a));const p=new T.Mesh(new T.PlaneGeometry(k*a,k),new T.MeshBasicMaterial({map:t,transparent:true,depthWrite:false}));p.position.z=.262;q.add(p)}
 const b=new T.Mesh(new T.ShapeGeometry(hexShape(.8)),gold);b.rotation.y=Math.PI;b.position.z=-.262;q.add(b);
 const s=new T.Sprite(new T.SpriteMaterial({map:shT,transparent:true,depthWrite:false}));s.scale.set(2.7,2.7,1);s.position.set(0,-.2,-.6);g.add(s);g.userData={q,s};return g}
const cell=(c,w)=>[c*1.5*1.06,w*Math.sqrt(3)*1.06];

// ---------- clouds, honey hexes, sparkles along the whole flight path
const clouds=[],hexes=[],pts=[];
for(let i=0;i<8;i++){
 for(let j=0;j<16;j++){const side=j%2?1:-1,z=-GAP*i-(j<7?2.5+R()*7:9.5+R()*26),far=z<-GAP*i-3;/*near clouds stay clear of the subject*/
  const m=sprite(cloud[j%3==0?1:0],mix(2.6,5.4,R()));m.position.set(side*(far?mix(3.4,11,R()):mix(5.4,7.6,R())),mix(-10,9.5,R()),z);m.userData.p=R()*9;S.add(m);clouds.push(m)}
 for(let j=0;j<4;j++){const m=sprite(cloud[j%2],mix(4,6,R()));m.position.set((j-1.5)*3.6,-8.6-R()*1.0,-GAP*i-3-R()*3);m.userData.p=R()*9;S.add(m);clouds.push(m)}
 // the gate of clouds the camera bursts through between scenes
 for(let j=0;j<9;j++){const a=j/9*6.283,m=sprite(cloud[j%2],5.2);m.position.set(Math.cos(a)*3.1,Math.sin(a)*4.4,-GAP*i-GAP*.4-j%3*2.2);m.userData.p=j;S.add(m);clouds.push(m)}
 for(let j=0;j<7;j++){const m=new T.Mesh(j%3?hOut:hBack,honey),k=mix(.35,.8,R());m.scale.setScalar(k);const sd=j%2?1:-1;m.position.set(sd*mix(3.5,5,R()),mix(-6.8,7,j/7+R()*.1),-GAP*i-mix(-3,6,R()));m.userData={p:R()*6,s:mix(.3,.8,R()),y:m.position.y};S.add(m);hexes.push(m)}}
for(let i=0;i<440;i++){const m=new T.Sprite(new T.SpriteMaterial({map:spark,transparent:true,depthWrite:false,blending:T.AdditiveBlending}));m.position.set((R()-.5)*14,(R()-.5)*19,16-R()*(GAP*7+34));{const q=((m.position.z%GAP)+GAP)%GAP;if((q<27||q>GAP-3)&&Math.abs(m.position.x)<4.2)m.position.z=-GAP*Math.max(0,Math.round(-m.position.z/GAP))-4-R()*8}m.userData={p:R()*6.3,k:mix(.1,.42,R()**2),y:m.position.y};S.add(m);pts.push(m)}

// ---------- phone
function phone(tex){const g=new T.Group(),w=4.5,h=9.3,rr=.68;const sh=(w,h,q)=>{const s=new T.Shape(),x=-w/2,y=-h/2;s.moveTo(x+q,y);s.lineTo(x+w-q,y);s.absarc(x+w-q,y+q,q,-Math.PI/2,0);s.lineTo(x+w,y+h-q);s.absarc(x+w-q,y+h-q,q,0,Math.PI/2);s.lineTo(x+q,y+h);s.absarc(x+q,y+h-q,q,Math.PI/2,Math.PI);s.lineTo(x,y+q);s.absarc(x+q,y+q,q,Math.PI,Math.PI*1.5);return s};
 const body=new T.ExtrudeGeometry(sh(w,h,rr),{depth:.3,bevelSize:.09,bevelThickness:.09,bevelSegments:8,curveSegments:24});body.translate(0,0,-.3);
 g.add(new T.Mesh(body,new T.MeshPhysicalMaterial({color:0xff86b4,metalness:.75,roughness:.22,clearcoat:1})));
 const bz=new T.Mesh(new T.ShapeGeometry(sh(w+.04,h+.04,rr),24),new T.MeshBasicMaterial({color:0x0d0912}));bz.position.z=.095;g.add(bz);
 const sw=w-.2,shh=h-.2,sg=new T.ShapeGeometry(sh(sw,shh,rr-.1),24),p=sg.attributes.position,uv=sg.attributes.uv;for(let i=0;i<p.count;i++)uv.setXY(i,p.getX(i)/sw+.5,p.getY(i)/shh+.5);
 const sc=new T.Mesh(sg,new T.MeshBasicMaterial({map:tex}));sc.position.z=.105;g.add(sc);
 for(const[y,l]of[[1.7,.9],[.6,.9]]){const b=new T.Mesh(new T.BoxGeometry(.1,l,.16),new T.MeshPhysicalMaterial({color:0xff86b4,metalness:.8,roughness:.25}));b.position.set(-w/2-.1,y,-.15);g.add(b)}
 const s=new T.Sprite(new T.SpriteMaterial({map:shT,transparent:true,depthWrite:false}));s.scale.set(9,14,1);s.position.set(0,-.5,-1.4);g.add(s);return g}
const cv=()=>{const c=document.createElement('canvas');c.width=774;c.height=1638;const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return[c.getContext('2d'),t]};
const rr=(x,a,b,w,h,q,f)=>{x.beginPath();x.roundRect(a,b,w,h,q);x.fillStyle=f;x.fill()};
const [k1,tx1]=cv(),[k2,tx2]=cv(),ph1=phone(tx1),ph2=phone(tx2);
const N1=.75,N2=1.75;
function lock(t){const x=k1,g=x.createLinearGradient(0,0,774,1638);g.addColorStop(0,'#5b2a86');g.addColorStop(.5,'#c14b8c');g.addColorStop(1,'#ffb27a');x.fillStyle=g;x.fillRect(0,0,774,1638);
 x.fillStyle='#ffffff14';for(const[a,b,q]of[[120,1330,230],[640,1100,300],[430,1560,210]]){x.beginPath();for(let i=0;i<6;i++)x.lineTo(a+q*Math.cos(i*1.0472),b+q*Math.sin(i*1.0472));x.fill()}
 rr(x,272,38,230,62,31,'#0a0710');x.fillStyle='#fff';x.textAlign='center';x.font='500 40px Inter';x.fillText('Tuesday',387,214);x.font='600 190px Inter';x.letterSpacing='-8px';x.fillText('11:47',383,392);x.letterSpacing='0px';
 [[N2,'Electricity bill','Not paid yet','#ffb51f',1],[N1,'Mobile data','0 MB left','#e8437f',0]].forEach(([s,a,b,c,ic],i)=>{const u=(t-s)/.5;if(u<=0)return;const y=(i==1?ss(N2,N2+.35,t)*204:0)+560,k=back(u);x.save();x.translate(387,y+88);x.scale(.7+.3*k,.7+.3*k);x.globalAlpha=cl(u*3);x.shadowColor='#2a083a66';x.shadowBlur=34;x.shadowOffsetY=12;rr(x,-345,-88,690,176,48,'#fffffff2');x.shadowColor='transparent';
  rr(x,-315,-56,112,112,34,c);x.fillStyle='#fff';if(ic){x.beginPath();for(const[p,q]of[[-250,-40],[-288,8],[-262,8],[-270,42],[-230,-8],[-256,-8]])x.lineTo(p,q);x.fill()}else for(let j=0;j<4;j++){x.globalAlpha=cl(u*3)*(j?.42:1);rr(x,-298+j*21,30-(18+j*17),14,18+j*17,5,'#fff')}x.globalAlpha=cl(u*3);
  x.textAlign='left';x.fillStyle='#2b1830';x.font='600 45px Inter';x.fillText(a,-172,-10);x.fillStyle=ic?'#75657c':'#e0245f';x.font='600 40px Inter';x.fillText(b,-172,44);x.restore()});tx1.needsUpdate=true}
// chat: [bubble, time, side]
const C0=CUT[6],CH=[[0,.4,1],[1,.8,0],[2,1.3,1],[3,1.9,0],[4,2.25,0],[5,3.7,1],[6,4.25,0],[7,5.5,0],[8,5.85,0]].map(c=>({b:c[0],t:C0+c[1],r:c[2]}));
{let y=0;const q=710/Math.max(...bub.map(b=>b.width));for(const c of CH){c.w=bub[c.b].width*q;c.h=bub[c.b].height*q;c.y=y;y+=c.h+20}}
function chat(t){const x=k2;x.fillStyle='#fdeef3';x.fillRect(0,0,774,1638);x.fillStyle='#f7dce7';for(let i=0;i<9;i++)for(let j=0;j<16;j++){const a=i*98+(j%2)*49,b=j*112;x.beginPath();for(let q=0;q<6;q++)x.lineTo(a+22*Math.sin(q*1.0472),b+22*Math.cos(q*1.0472));x.lineWidth=3;x.strokeStyle='#f8dfe9';x.closePath();x.stroke()}
 const view=1638-250-150;let bot=0;for(const c of CH)bot=mix(bot,c.y+c.h,ss(c.t-.12,c.t+.28,t));const off=Math.max(0,bot-view+20);
 for(const c of CH){const u=(t-c.t)/.36;if(u<=0)continue;const y=240+c.y-off;if(y>1638||y+c.h<150)continue;const k=.6+.4*back(u),X=c.r?774-34-c.w:34;x.save();x.translate(c.r?774-34:34,y+c.h);x.scale(k,k);x.globalAlpha=cl(u*3);x.shadowColor='#8a3a6030';x.shadowBlur=16;x.shadowOffsetY=5;x.drawImage(bub[c.b],c.r?-c.w:0,-c.h,c.w,c.h);x.restore()}
 rr(x,0,0,774,216,0,'#e8437f');rr(x,272,38,230,58,29,'#0a0710');x.save();x.beginPath();x.arc(112,154,43,0,7);x.clip();x.drawImage(avatar,60,102,104,104);x.restore();x.fillStyle='#fff';x.textAlign='left';x.font='600 42px Fr';x.fillText('Bunbee.co',176,152);x.font='500 28px Fr';x.globalAlpha=.9;x.fillText('Click & Pay · online',176,190);x.globalAlpha=1;x.lineWidth=7;x.strokeStyle='#fff';x.lineCap='round';x.beginPath();x.moveTo(50,134);x.lineTo(30,154);x.lineTo(50,174);x.stroke();
 rr(x,0,1638-140,774,140,0,'#fdeef3');rr(x,28,1638-126,600,88,44,'#fff');x.fillStyle='#a98f9d';x.font='400 32px Inter';x.fillText('Message',70,1638-70);x.beginPath();x.arc(694,1638-82,46,0,7);x.fillStyle='#22b45f';x.fill();x.fillStyle='#fff';x.beginPath();x.moveTo(676,1536);x.lineTo(720,1556);x.lineTo(676,1577);x.lineTo(682,1559);x.closePath();x.fill();tx2.needsUpdate=true}
G[0].add(ph1);G[6].add(ph2);

// ---------- bee (animated sprite)
const mkBee=h=>{const m=sprite(bee[0],h);m.renderOrder=5;return m};
const bA=mkBee(6.6),bB=mkBee(1.9),bC=mkBee(2.7),bD=mkBee(4.7),bW=mkBee(2.7);G[1].add(bA);G[4].add(bC);G[7].add(bD);G[6].add(bW);

// ---------- telco comb: which of the six each service covers
const TEL=[['celcom',0,1],['umobile',1,.5],['tunetalk',1,-.5],['unifi',0,-1],['yes',-1,-.5],['digi',-1,.5]],SETS=[['celcom','digi','umobile','tunetalk','yes'],TEL.map(t=>t[0]),['celcom','digi','umobile','tunetalk']],TS=[7.2,9.6,11.4];
const tel=TEL.map(([n,c,w],i)=>{const g=tile(n);g.userData.n=n;[g.userData.x,g.userData.y]=cell(c,w);g.userData.i=i;G[2].add(g);return g});
const mid=tile();G[2].add(mid);bB.position.z=.7;mid.add(bB);
// ---------- bills
const Q3=[-1,0,1].flatMap(c=>[1,0,-1].map(w=>[c,w+(c?0:-.5)])),Q5=[[-1,1],[1,1],[0,.5-.0],[-1,0],[1,0]];
const BS=[[13.2,['tnb','sarawak','sesb','las','indah','kuching','satu','kelantan','drop'],[[0,1],[-1,.5],[1,.5],[-1,1.5],[0,0],[1,1.5],[-1,-.5],[0,-1],[1,-.5]],1.18],[15.6,['unifi','yes'],[[-.62,.25],[.62,.25]],1.75],[16.8,['celcom','digi','umobile','unifi','yes'],[[0,0],[-1,.5],[1,.5],[-1,-.5],[1,-.5]],1.32],[18.6,['mbas','mpkb','mppd','mpsj','sepang'],[[0,0],[-1,.5],[1,.5],[-1,-.5],[1,-.5]],1.32]];
const bill=BS.map(([t0,ns,ps,k],s)=>ns.map((n,i)=>{const g=tile(n),[x,y]=cell(...ps[i]);g.userData={...g.userData,x:x*k,y:y*k,k,t0,t1:s<3?BS[s+1][0]:99,i};G[3].add(g);return g})).flat();
// ---------- no travelling / queues / cash
const card=(txt,cross)=>{const c=document.createElement('canvas');c.width=1200;c.height=300;const x=c.getContext('2d');x.fillStyle='#fff';x.font='600 116px Fr';x.fillStyle='#4a2036';x.textBaseline='middle';if(cross){rr(x,60,68,164,164,82,'#e8437f');x.strokeStyle='#fff';x.lineWidth=20;x.lineCap='round';x.beginPath();x.moveTo(110,118);x.lineTo(174,182);x.moveTo(174,118);x.lineTo(110,182);x.stroke();x.fillStyle='#4a2036';x.fillText(txt,280,156)}else{x.textAlign='center';x.fillText(txt,600,156)}const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
const slab=(w,h,q,mat)=>{const p=[];for(const[x,y,a]of[[1,1,0],[-1,1,1],[-1,-1,2],[1,-1,3]])for(let k=0;k<=20;k++){const b=(a+k/20)*Math.PI/2;p.push(new T.Vector2(x*(w/2-q)+q*Math.cos(b),y*(h/2-q)+q*Math.sin(b)))}const s=new T.Shape(p);const g=new T.ExtrudeGeometry(s,{depth:.26,bevelSize:.06,bevelThickness:.06,bevelSegments:6,curveSegments:16});g.translate(0,0,-.26);return new T.Mesh(g,mat)};
const pink=new T.MeshPhysicalMaterial({color:0xff6fa6,roughness:.2,clearcoat:1}),lil=new T.MeshPhysicalMaterial({color:0xa877ec,roughness:.2,clearcoat:1});
const plate=(w,h,txt,cross,edge,fs)=>{const g=new T.Group(),q=h/2-.02,b=slab(w+.14,h+.14,q+.06,edge);b.position.z=-.09;g.add(b,slab(w,h,q,white));const p=new T.Mesh(new T.PlaneGeometry(fs*4,fs),new T.MeshBasicMaterial({map:card(txt,cross),transparent:true,depthWrite:false}));p.position.z=.075;if(cross)p.position.x=(fs*4-w)/2-.02;g.add(p);const s=new T.Sprite(new T.SpriteMaterial({map:shT,transparent:true,depthWrite:false}));s.scale.set(w*1.35,h*2.2,1);s.position.set(0,-.35,-.7);g.add(s);return g};
const nos=['No traveling','No queues','No cash'].map((n,i)=>{const g=plate(5.5,1.42,n,1,pink,1.36);G[4].add(g);g.userData.t=20.75+i*.5;return g});
// ---------- wallets
const WL=[['DuitNow QR',3.1,-1.05,3.1],['MAE',1.75,1.95,3.1],["Touch 'n Go eWallet",5.1,0,1.55],['Setel',2,-1.5,0],['GrabPay',2.6,1.2,0],['ShopeePay',2.95,-1.12,-1.55],['Boost',1.95,1.7,-1.55]].map(([n,w,x,y],i)=>{const g=plate(w,1.02,n,0,i%2?pink:lil,1.0);g.userData={x,y:y+.2,i};G[5].add(g);return g});
const coins=[];{const cg=new T.CylinderGeometry(.5,.5,.1,48),e=new T.TorusGeometry(.46,.055,12,48);for(let i=0;i<26;i++){const g=new T.Group(),a=new T.Mesh(cg,gold);a.rotation.x=Math.PI/2;const hx=new T.Mesh(hBack,gold);hx.scale.set(.32,.32,.3);g.add(a,hx);for(const z of[.05,-.05]){const o=new T.Mesh(e,gold);o.position.z=z;g.add(o)}g.userData={x:(R()-.5)*8.6,z:mix(-5,1.2,R()),p:R(),s:mix(.6,1.15,R()),v:mix(.16,.3,R())};if(Math.abs(g.userData.x)<3.3)g.userData.z=mix(-6,-2.6,R());G[5].add(g);coins.push(g)}}
// brand burst + end hearts
const burst=[...Array(34)].map((_,i)=>{const m=i%3?new T.Mesh(i%2?hOut:hBack,i%4?honey:gold):sprite(heart,.8);const a=R()*6.283;m.userData={a,v:mix(5,11,R()),k:mix(.18,.5,R()),z:mix(-4,5,R()),w:R()*4};G[1].add(m);return m});
const hearts=[...Array(14)].map((_,i)=>{const m=sprite(heart,mix(.4,.85,R()));m.userData={...m.userData,x:(i%2?1:-1)*mix(1.6,3.9,R()),p:R(),z:mix(-1.5,1,R())};G[7].add(m);return m});

// ---------- camera: rest in each scene, dash through the clouds between them
const DASH=.5,CZ=25;
function camZ(t){let i=0;while(i<7&&t>=CUT[i+1])i++;const at=j=>CZ-GAP*j;const drift=j=>-(t-CUT[j])*.16;
 let z=at(i)+drift(i);if(i<7){const u=cl((t-(CUT[i+1]-DASH))/DASH);z-=(GAP*.5)*u*u*u}if(i>0){const u=cl((t-CUT[i])/.62);z+=GAP*.5*(1-u)**3}else{const u=cl(t/.9);z+=13*(1-u)**3}
 if(i==7){const u=cl((t-(DUR-DASH))/DASH);z-=GAP*.5*u*u*u}return[z,i]}
const o2=$('out').getContext('2d');
const float=(g,x,y,t,p,a=.09)=>{g.position.x=x+a*.6*Math.sin(t*1.1+p);g.position.y=y+a*Math.sin(t*1.5+p*1.7)};
function world(t){const[z,i]=camZ(t);cam.position.set(.32*Math.sin(t*.45),.25*Math.sin(t*.37+1),z);cam.rotation.set(.012*Math.sin(t*.5),.016*Math.sin(t*.45),.012*Math.sin(t*.33));
 key.position.set(4,8,z);key.target.position.set(0,0,z-20);rim.position.set(-7,-2,z-6);rim.target.position.set(0,0,z-18);
 let a=PAL[i],b=PAL[i],k=0;if(t>CUT[i+1]-DASH){b=PAL[i+1];k=.5*ss(CUT[i+1]-DASH,CUT[i+1],t)}else if(i&&t<CUT[i]+.5){a=PAL[i-1];b=PAL[i];k=.5+.5*ss(CUT[i],CUT[i]+.5,t)}
 ['a','b','c'].forEach((n,j)=>skyU[n].value.copy(a[j]).lerp(b[j],k));skyU.t.value=t;const night=i==0?1-ss(CUT[1]-DASH,CUT[1],t)*.7:i==7?ss(DUR-DASH,DUR,t):0;skyU.g.value=mix(.55,0,night);
 S.environmentIntensity=mix(.8,.5,night);key.intensity=mix(2.1,1.2,night);
 const dash=Math.max(...CUT.slice(1).map(c=>ss(c-.36,c-.04,t)*(1-ss(c+.02,c+.36,t))));
 const tint=new T.Color(1,1,1).lerp(new T.Color('#8a68b8'),night*.92);
 for(const m of clouds){const d=z-m.position.z;m.visible=d>.4&&d<75;if(!m.visible)continue;m.material.color.copy(tint);m.material.opacity=cl((d-.4)/3)*cl((75-d)/22);m.position.x+=0;m.center.set(.5+.012*Math.sin(t*.7+m.userData.p),.5+.02*Math.sin(t*.9+m.userData.p))}
 for(const m of hexes){const d=z-m.position.z;m.visible=d>1&&d<40;m.rotation.set(t*m.userData.s*.6+m.userData.p,t*m.userData.s+m.userData.p,0);m.position.y=m.userData.y+.2*Math.sin(t*.9+m.userData.p);if(i==0&&m.userData.y>3.5)m.visible=false}
 for(const m of pts){const d=z-m.position.z;m.visible=d>.6&&d<44;m.scale.setScalar(m.userData.k*(1+.6*Math.sin(t*2.6+m.userData.p)));m.material.opacity=.8*cl((44-d)/10);m.position.y=m.userData.y+(t*.18)}
 G.forEach((g,j)=>g.visible=Math.abs(i-j)<1||(j==i+1&&t>CUT[i+1]-DASH));
 const bf=bee[Math.floor(t*30+1e-6)%60];for(const m of[bA,bB,bC,bD,bW])m.material.map=bf;
 // 0 phone, problem
 if(G[0].visible){const u=eo(t/1.1),sk=x=>t>x&&t<x+.55?Math.sin((t-x)*62)*(1-(t-x)/.55):0,q=sk(N1)+sk(N2);ph1.position.set(q*.05,-1.5+.1*Math.sin(t*1.4)-(1-u)*2.4,0);ph1.rotation.set(-.05+.03*Math.sin(t),mix(-1.5,-.24,u)+.2*ss(1.1,3.4,t),.035+q*.018);ph1.scale.setScalar(1.1)}
 // 1 brand
 if(G[1].visible){const s=t-CUT[1],u=back((s-.12)/.7);bA.scale.set(6.6*(.4+.6*u),6.6*(.4+.6*u),1);bA.material.opacity=cl((s+.1)*5);bA.position.set(.25*Math.sin(t*1.2),-1.05+.18*Math.sin(t*2.2)-(1-eo(s/.8))*5,1);bA.material.rotation=.05*Math.sin(t*1.6);
  for(const m of burst){const d=m.userData,e=s<0?0:eo(s/1.5)*d.v*.62+s*.12,kk=d.k*cl(s*6)*(1-ss(2.6,3.5,s)*.2);m.position.set(Math.cos(d.a)*e*.72,Math.sin(d.a)*e*1.05-s*s*.05,d.z);if(m.isSprite)m.scale.set(kk*2,kk*1.9,1);else{m.scale.setScalar(Math.max(kk,1e-3));m.rotation.set(s*d.w,s*2+d.w,s)}m.visible=s>0}}
 // 2 telcos
 if(G[2].visible){const K=1.42,s=t-CUT[2];G[2].scale.setScalar(K);G[2].position.y=-.75;G[2].rotation.set(-.05+.05*Math.sin(t*.8),.13*Math.sin(t*.9-.6),0);let si=0;while(si<2&&t>=TS[si+1])si++;
  const u=back((s-.15)/.6);mid.scale.setScalar(Math.max(.001,u));mid.rotation.y=(1-eo((s-.15)/.9))*3.2;mid.position.z=.12*Math.sin(t*2);bB.position.y=.02+.05*Math.sin(t*3);
  for(const g of tel){const d=g.userData,st=.3+d.i*.1,e=(s-st)/.75,a=eo(e);
   const has=j=>SETS[j].includes(d.n)?1:0,on=si?mix(has(si-1),has(si),ss(TS[si]+d.i*.035,TS[si]+.42+d.i*.035,t)):has(0);
   const flip=si?ss(TS[si]+d.i*.05,TS[si]+.6+d.i*.05,t)*Math.PI*2:0; // every tile spins when the service changes
   g.visible=e>0;const orb=(1-a)*2.6,cx=d.x*Math.cos(orb)-d.y*Math.sin(orb),cy=d.x*Math.sin(orb)+d.y*Math.cos(orb),f=1+(1-a)*1.9;
   float(g,cx*f,cy*f,t,d.i,.045);g.position.z=(1-a)*5+.1*Math.sin(t*1.8+d.i)-.1;g.scale.setScalar(Math.max(.001,back(e)*mix(.86,1,on)));
   d.q.rotation.set((1-a)*2,(1-a)*4+flip+Math.PI*(1-on),0);d.s.material.opacity=a}}
 // 3 bills
 if(G[3].visible){G[3].position.y=-1;G[3].rotation.set(-.04+.04*Math.sin(t*.8),.12*Math.sin(t*.95),0);
  for(const g of bill){const d=g.userData,s=t-d.t0-(d.t0==13.2?.25:.12)-d.i*.055,x=t-(d.t1-.3)-d.i*.02,a=eo(s/.6),o=x>0?cl(x/.3)**2:0;g.visible=s>0&&o<1;if(!g.visible)continue;float(g,d.x*(1+(1-a)*.9),d.y*(1+(1-a)*.5)+o*0,t,d.i,.05);g.position.z=(1-a)*-9+o*0+.1*Math.sin(t*1.7+d.i);
   g.scale.setScalar(Math.max(.001,d.k*back(s/.55)*(1-o)));d.q.rotation.set(0,(1-a)*-3.4+o*2.2,(1-a)*.4);d.s.material.opacity=a*(1-o)}}
 // 4 no ...
 if(G[4].visible){nos.forEach((g,j)=>{const s=(t-g.userData.t)/.62,a=eo(s);g.visible=s>0;g.position.set((1-a)*(j%2?8:-8)+.06*Math.sin(t+j),3.15-j*1.95+.06*Math.sin(t*1.6+j),(1-a)*3);g.rotation.set(.05*Math.sin(t*1.2+j),(1-a)*(j%2?-1.7:1.7)+.09*Math.sin(t*1.1+j*1.3),(1-back(s))*.25);g.scale.setScalar(.98)});
  const s=t-20.6;bC.position.set(mix(5.4,2.15,eo(s/1.1)),4.95+.16*Math.sin(t*2.4),1.2);bC.material.rotation=.12*Math.sin(t*2)}
 // 5 wallets
 if(G[5].visible){const s=t-CUT[5];for(const g of WL){const d=g.userData,e=(s-.2-d.i*.1)/.95,a=eo(e),an=(1-a)*(3.4+d.i*.35)+d.i,rad=(1-a)*4.6;g.visible=e>0;const hit=CUT[5]+1.5+d.i*.24,p=Math.exp(-(((t-hit)/.13)**2));float(g,d.x+Math.sin(an)*rad,d.y+(1-a)*(d.i%2?4:-4),t,d.i,.07);g.position.z=Math.cos(an)*rad*1.1-(1-a)*3+p*.9;g.rotation.set(0,(1-a)*5+.08*Math.sin(t+d.i),.02*Math.sin(t*1.3+d.i));g.scale.setScalar(Math.max(.001,1.06*Math.min(1.1,.3+.7*a)))}
  for(const c of coins){const d=c.userData,y=((d.p-s*d.v)%1+1)%1;c.position.set(d.x,mix(-8.5,8.5,y),d.z);c.scale.setScalar(d.s*cl(s*3));c.rotation.set(s*2.4+d.p*9,s*3*d.s+d.p*5,.3)}}
 // 6 steps
 if(G[6].visible){const s=t-CUT[6],u=eo(s/1.1);const sw=[0,1.8,3.6,5.4].reduce((m,q,j)=>j?mix(m,(j%2?1:-1)*.2,ss(q-.15,q+.55,s)):m,-.2);ph2.position.set(0,-.78+.08*Math.sin(t*1.4)-(1-u)*3,0);ph2.rotation.set(-.03,mix(2.4,sw,u),.01*Math.sin(t));ph2.scale.setScalar(1.24);
  bW.position.set(mix(6,2.85,eo((s-.5)/.9)),-5.35+.16*Math.sin(t*2.3),1.8);bW.material.rotation=.1*Math.sin(t*1.9)}
 // 7 end
 if(G[7].visible){const s=t-CUT[7];bD.position.set(.12*Math.sin(t*1.3),-2.15+.14*Math.sin(t*2.2)-(1-eo((s-.5)/.9))*9,1);bD.material.rotation=.05*Math.sin(t*1.7);
  for(const m of hearts){const d=m.userData,y=((d.p+s*.16)%1);m.position.set(d.x+.3*Math.sin(t*1.4+d.p*9),mix(-6.5,6.5,y),d.z);m.scale.set(d.h*d.a,d.h,1);m.material.opacity=cl(y*5)*cl((1-y)*5)*cl(s*2);m.material.rotation=.25*Math.sin(t+d.p*8)}}
 return dash}
function draw(t){const n0=CUT.slice(1).some(c=>Math.abs(t-c)<.42)||t<.25?12:1;let dash=0;if(n0==1){world(t);r.render(S,cam);o2.globalAlpha=1;o2.drawImage(r.domElement,0,0)}
 else for(let k=0;k<n0;k++){let q=t+((k+.5)/n0-.5)/48;const c=CUT.find(c=>c&&Math.sign(q-c)!=Math.sign(t+1e-6-c)&&Math.abs(q-c)<.03);if(c&&c<DUR)q=t>=c-1e-6?Math.max(q,c+1e-4):Math.min(q,c-1e-4);q=Math.max(0,Math.min(DUR-1e-4,q));world(q);r.render(S,cam);o2.globalAlpha=1/(k+1);o2.drawImage(r.domElement,0,0)}
 // white-out in the middle of each cloud dash hides the jump between scenes
 let f=0;for(const c of CUT.slice(1,8))f=Math.max(f,ss(c-.2,c-.02,t)*(1-ss(c+.0,c+.34,t)));f=Math.max(f*.94,0);if(f>0){o2.globalAlpha=f;o2.fillStyle='#fff4fa';o2.fillRect(0,0,W,H)}
 const e=Math.max(ss(DUR-.24,DUR-.03,t),1-ss(0,.3,t));if(e>0){o2.globalAlpha=e;o2.fillStyle='#2a1746';o2.fillRect(0,0,W,H)}}
// ---------- overlay text
const show=(id,a,b,t,o={})=>{const e=$(id),u=(t-a)/(o.d||.55),v=(t-b)/.26,k=o.pop?back(u):1,p=cl(u*2.6)*(1-cl(v));e.style.opacity=p;if(!p)return;const bl=(1-eo(u))*(o.pop?0:16)+cl(v)*8;e.style.filter=bl>.2?`blur(${bl.toFixed(2)}px)`:'none';e.style.transform=`translateY(${((1-eo(u))*(o.pop?26:64)-cl(v)**2*46).toFixed(2)}px) scale(${(o.pop?.6+.4*k:1)*(o.k||1)*(1+cl(v)*.05)})`};
function ui(t){const E=CUT.map(c=>c-.42);
 show('t1',.45,E[1],t);show('t2',1.5,E[1],t);
 show('logo',3.95,E[2],t,{pop:1,d:.7,k:1+.012*Math.sin(t*2)});show('l1',4.5,E[2],t,{pop:1});show('l2',4.95,E[2],t);
 show('p1',7.45,9.5,t,{pop:1});show('p2',9.62,11.3,t,{pop:1});show('p3',11.42,E[3],t,{pop:1});
 show('b0',13.4,E[4],t,{pop:1});show('b1',13.65,15.4,t,{pop:1});show('b2',15.62,16.6,t,{pop:1,d:.4});show('b3',16.82,18.4,t,{pop:1});show('b4',18.62,E[4],t,{pop:1});
 show('n1',22.15,E[5],t);show('n2',22.5,E[5],t);show('w0',24.2,E[6],t,{pop:1});
 const s=CUT[6];show('s1',s+.2,s+1.6,t,{pop:1});show('s2',s+1.82,s+3.4,t,{pop:1});show('s3',s+3.62,s+5.2,t,{pop:1});show('s4',s+5.42,E[7],t,{pop:1});
 const q=CUT[7],X=DUR-.42;show('elogo',q+.15,X,t,{pop:1});show('e1',q+.6,X,t);show('e2',q+.9,X,t);show('e3',q+1.2,X,t);
 const tap=q+3.1,pr=Math.exp(-(((t-tap)/.09)**2));show('cta',q+1.7,X,t,{pop:1,k:1+.018*Math.sin(t*5)-.07*pr});show('e5',q+2.1,X,t);
 const v=(t-tap)/.6,rp=$('rip');rp.style.opacity=v>0&&v<1?(1-v)*.9:0;rp.style.transform=`translate(640px,1470px) scale(${.2+1.5*eo(v)})`}
window.seek=t=>{if(t<4)lock(t);if(t>CUT[6]-.6&&t<CUT[7]+.1)chat(t);draw(t);ui(t);r.getContext().finish()};window.DUR=DUR;window.ready=1;
if(!new URLSearchParams(location.search).has('r')){const z=performance.now();(function f(){seek((performance.now()-z)/1000%DUR);requestAnimationFrame(f)})()}
