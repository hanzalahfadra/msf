import {chromium} from '/opt/node22/lib/node_modules/playwright/index.mjs';import fs from 'fs';
const b=await chromium.launch();const slugs=[...fs.readFileSync('out/preview/index.html','utf8').matchAll(/data-page="([\w-]+)"/g)].map(m=>m[1]);
fs.mkdirSync('shots',{recursive:true});
const over=()=>[...document.querySelectorAll('h1,h2,h3,p,a,button,input,select,strong,dd,li,mark')].filter(e=>e.offsetParent&&!e.closest('.fleet ul')&&e.getBoundingClientRect().right>innerWidth+1).length;
const run=async w=>{const c=await b.newContext({viewport:{width:w,height:w<800?844:800},ignoreHTTPSErrors:true});const g=await c.newPage();g.on('pageerror',e=>console.log('ERR',w,e.message));g.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));
 await g.goto('file://'+process.cwd()+'/out/preview/index.html');await g.waitForTimeout(700);
 for(const s of slugs){await g.evaluate(h=>{location.hash=h},s);await g.waitForTimeout(80);const r=await g.evaluate(over);if(r)console.log('OVER',w,s,r);if(w==390||w==1280)await g.screenshot({path:`shots/${s}-${w}.jpg`,fullPage:true,type:'jpeg',quality:80});}
 if(w==390){await g.evaluate(()=>{location.hash='home'});await g.waitForTimeout(80);await g.click('.menu summary');await g.screenshot({path:'shots/menu.jpg',type:'jpeg'});await g.click('.menu a[href="#services"]');await g.waitForTimeout(80);await g.click('main:not([hidden]) a[href="#airport-transfers"]');await g.waitForTimeout(80);await g.click('main:not([hidden]) [data-kind]');await g.waitForTimeout(80);
  console.log(await g.evaluate(()=>[location.hash,document.querySelector('.menu').open,document.querySelector('#b-kind').value]));
  await g.click('#b-trip .send');console.log(await g.textContent('#b-trip .err'));
  await g.fill('#b-from','GL1 1AA');await g.fill('#b-to','Bristol Airport');await g.fill('#b-date','2027-01-08');await g.fill('#b-time','05:30');await g.fill('#b-notes','Two cases');console.log(await g.textContent('#b-trip .msg'));}
 await c.close();};
const live=async()=>{const g=await (await b.newContext({viewport:{width:390,height:844}})).newPage();g.on('pageerror',e=>console.log('LIVEERR',e.message));g.on('response',r=>r.status()>399&&console.log('LIVE',r.status(),r.url()));
 const seen=new Set(),q=['/'];while(q.length){const u=q.pop();if(seen.has(u))continue;seen.add(u);await g.goto('http://127.0.0.1:8123'+u);const i=await g.evaluate(()=>({l:[...document.querySelectorAll('a[href^="/"]')].map(a=>a.getAttribute('href')),t:document.body.innerText.includes('To confirm'),p2:document.body.innerText.includes('07725'),f:[...document.fonts].filter(x=>x.status=='loaded').length,h:document.querySelectorAll('h1').length}));if(i.t||i.p2||i.h!=1||i.f<2)console.log('LIVE?',u,i.t,i.p2,i.h,i.f);q.push(...i.l);}
 console.log('live pages',seen.size);await g.goto('http://127.0.0.1:8123/school-transport');await g.click('[data-kind]');await g.waitForURL('**/book');console.log(await g.inputValue('#b-kind'));
 await g.setViewportSize({width:1200,height:630});await g.goto('http://127.0.0.1:8123/');await g.addStyleTag({content:'header,.fleet,.bar{display:none!important}.hero .stage{min-height:630px!important;padding-bottom:0!important}'});await g.waitForTimeout(300);await g.screenshot({path:'share.jpg',type:'jpeg',quality:88});};
await Promise.all([run(360),run(390),run(768),run(1280),live()]);await b.close();
