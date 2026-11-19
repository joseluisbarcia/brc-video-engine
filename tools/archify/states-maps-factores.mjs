import {chromium} from '/root/.claude/skills-src/teardown/node_modules/playwright/index.mjs';
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome'});
const p=await b.newPage({viewport:{width:1100,height:900},deviceScaleFactor:2});
await p.goto('file:///home/claude/arch/maps-factores2.html');await p.waitForTimeout(1500);
const S=[['busqueda'],['busqueda','relevancia','b-r'],['busqueda','relevancia','b-r','distancia','b-d'],['busqueda','relevancia','b-r','distancia','b-d','prominencia','b-p'],['busqueda','relevancia','b-r','distancia','b-d','prominencia','b-p','top3','r-t','d-t','p-t']];
for (let k=0;k<S.length;k++){
  await p.evaluate((show)=>{const s=[...document.querySelectorAll('svg')].sort((a,b)=>b.outerHTML.length-a.outerHTML.length)[0];
    s.querySelectorAll('.ambient-edge-flow').forEach(e=>e.style.display='none');
    for (const g of s.children){ if(g.tagName!=='g') continue;
      const nid=g.id.startsWith('node-')?g.id.slice(5):null; const ed=g.querySelector('path[data-edge-id]'); const eid=ed&&ed.dataset.edgeId;
      if(nid) g.style.opacity=show.includes(nid)?1:0;
      else if(eid) g.style.opacity=show.includes(eid)?1:0;
      else if(g.querySelector('[data-legend-kind]')) g.style.display='none';
      else if(g.classList.contains('relationship-hit-overlay')) g.style.display='none';
    }},S[k]);
  const clip=await p.evaluate(()=>{const s=[...document.querySelectorAll('svg')].sort((a,b)=>b.outerHTML.length-a.outerHTML.length)[0];
    let r=null; s.querySelectorAll('g[id^=node-]').forEach(g=>{const b=g.getBoundingClientRect(); r=r?{l:Math.min(r.l,b.left),t:Math.min(r.t,b.top),r:Math.max(r.r,b.right),b:Math.max(r.b,b.bottom)}:{l:b.left,t:b.top,r:b.right,b:b.bottom}});
    const m=24; return {x:r.l-m,y:r.t-m,width:r.r-r.l+2*m,height:r.b-r.t+2*m};});
  await p.screenshot({path:`s${k}.png`, clip});
}
await b.close();
