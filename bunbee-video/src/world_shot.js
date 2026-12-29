// node src/world_shot.js SPRITES OUTDIR part n frames | node src/world_shot.js SPRITES OUTDIR times t1,t2,...
const {chromium}=require('playwright');const [,,S,O,a,b,c]=process.argv;(async()=>{const br=await chromium.launch({args:['--allow-file-access-from-files']}),p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log(e.message));await p.goto('file://'+__dirname+'/world.html?s=file://'+S);await p.evaluate(o=>init(o),a=='times');
const go=async(t,f)=>{await p.evaluate(t=>draw(t),t);await p.screenshot({path:f,type:'jpeg',quality:95})};
if(a=='times')for(const t of b.split(','))await go(+t,`${O}/t${(+t).toFixed(2).padStart(5,'0')}.jpg`);else for(let i=+a;i<+c;i+=+b)await go(i/30,`${O}/f${String(i).padStart(3,'0')}.jpg`);await br.close()})()
