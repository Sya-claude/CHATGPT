// node feedback.js  -> post (4:5) and story (9:16), 1x and 2x
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [h,H] of [['post',1350],['story',1920]])for(const s of [1,2]){const p=await b.newPage({viewport:{width:1080,height:H},deviceScaleFactor:s});await p.goto('file://'+__dirname+'/feedback.html#'+h);await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:`${__dirname}/../click-pay-kata-pelanggan-v3-${h}-${1080*s}x${H*s}.png`});await p.close()}
await b.close()})()
