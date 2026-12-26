// Capture a local HTML file using Chrome DevTools. No network server required.
const {spawn}=require('node:child_process');
const {mkdtempSync,writeFileSync}=require('node:fs');
const {tmpdir}=require('node:os');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
async function main(){
  const [input,output,width='1440',height='1000']=process.argv.slice(2);
  const chrome=process.env.CHROME_PATH || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
  const proc=spawn(chrome,['--headless=new','--disable-background-networking','--no-first-run',
    ...(process.env.FACTORY_DISABLE_WEBGL ? ['--disable-webgl'] : []),
    '--remote-debugging-port=0','--user-data-dir='+mkdtempSync(path.join(tmpdir(),'factory-capture-')),'about:blank'],
    {windowsHide:true,stdio:['ignore','ignore','pipe']});
  try{
    const port=await new Promise((r,j)=>{let s='';proc.stderr.on('data',b=>{s+=b;let m=s.match(/DevTools listening on ws:\/\/127\.0\.0\.1:(\d+)/);if(m)r(m[1])});proc.on('error',j);setTimeout(()=>j(Error('Chrome timeout')),15000).unref()});
    const target=await (await fetch('http://127.0.0.1:'+port+'/json/new?about:blank',{method:'PUT'})).json();
    const ws=new WebSocket(target.webSocketDebuggerUrl);
    await new Promise((r,j)=>{ws.onopen=r;ws.onerror=j});
    let id=0;const pending=new Map();
    ws.onmessage=e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){const [r,j]=pending.get(m.id);pending.delete(m.id);m.error?j(Error(m.error.message)):r(m.result)}};
    const call=(method,params={})=>new Promise((r,j)=>{const n=++id;pending.set(n,[r,j]);ws.send(JSON.stringify({id:n,method,params}))});
    await call('Page.enable');
    if(process.env.FACTORY_MOTION_PROBE){
      await call('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{
        const samples=[];window.__factoryHeroSamples=samples;
        function sample(){
          const h=document.querySelector('.hero h1');
          if(h){const s=getComputedStyle(h);samples.push({time:performance.now(),opacity:s.opacity,transform:s.transform,visibility:s.visibility})}
          if(performance.now()<1800)requestAnimationFrame(sample);
        }requestAnimationFrame(sample);
      })()`});
    }
    await call('Emulation.setDeviceMetricsOverride',{width:Number(width),height:Number(height),deviceScaleFactor:1,mobile:false});
    const url = /^http:\/\/127\.0\.0\.1:\d+\//.test(input)
      ? input : pathToFileURL(path.resolve(input)).href;
    await call('Page.navigate',{url});
    await new Promise(r=>setTimeout(r,process.env.FACTORY_MOTION_PROBE?1900:800));
    const shot=await call('Page.captureScreenshot',{format:'png'});
    writeFileSync(output,Buffer.from(shot.data,'base64'));
    if(process.env.FACTORY_MOTION_PROBE){
      const evaluate=async expression=>(await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true})).result.value;
      const state=()=>evaluate(`(()=>{
        const canvas=[...document.querySelectorAll('canvas')].map(c=>{
          const gl=c.getContext('webgl2');
          let fallbackHash=null;
          if(!gl){
            const data=c.toDataURL();let hash=2166136261;
            for(let i=0;i<data.length;i++)hash=Math.imul(hash^data.charCodeAt(i),16777619);
            fallbackHash=(hash>>>0).toString(16);
          }
          return {width:c.width,height:c.height,webgl:!!gl,lost:gl?gl.isContextLost():null,
            renderer:gl?gl.getParameter(gl.RENDERER):null,fallbackHash};
        });
        return {gsap:window.gsap?.version||null,scrollTrigger:window.ScrollTrigger?.version||null,
          triggers:window.ScrollTrigger?.getAll?.().map(t=>({progress:t.progress,start:t.start,end:t.end}))||[],
          canvas,reduced:matchMedia('(prefers-reduced-motion: reduce)').matches,
          scrollY,viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,
          height:document.documentElement.scrollHeight,
          scene:window.scene?.status||null};
      })()`);
      const initial=await state();
      const hero=await evaluate(`(()=>{const a=window.__factoryHeroSamples||[];
        return {samples:a.length,first:a[0],last:a[a.length-1],
          distinctStyles:[...new Set(a.map(x=>x.opacity+' '+x.transform+' '+x.visibility))].length}})()`);
      const hoverTarget=await evaluate(`(()=>{const e=document.querySelector('nav a');if(!e)return null;
        const b=e.getBoundingClientRect(),s=getComputedStyle(e);return {x:b.x+b.width/2,y:b.y+b.height/2,color:s.color,transform:s.transform}})()`);
      let hover=null;
      if(hoverTarget){
        await call('Input.dispatchMouseEvent',{type:'mouseMoved',x:hoverTarget.x,y:hoverTarget.y});
        await new Promise(r=>setTimeout(r,300));
        hover=await evaluate(`(()=>{const e=document.querySelector('nav a'),s=getComputedStyle(e);
          return {matches:e.matches(':hover'),color:s.color,transform:s.transform}})()`);
        await call('Input.dispatchMouseEvent',{type:'mouseMoved',x:1,y:1});
      }
      const frames=await evaluate(`new Promise(resolve=>{
        let start=performance.now(),last=start,intervals=[];
        function frame(now){intervals.push(now-last);last=now;
          if(now-start<900)requestAnimationFrame(frame);
          else resolve({count:intervals.length,elapsed:now-start,
            maxMs:Math.max(...intervals),meanMs:intervals.reduce((a,b)=>a+b,0)/intervals.length})}
        requestAnimationFrame(frame);
      })`);
      await call('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
      await call('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
      const keyboard=await evaluate(`({tag:document.activeElement.tagName,href:document.activeElement.getAttribute('href'),text:document.activeElement.textContent?.trim().slice(0,60)})`);
      const traversal=[keyboard];
      let anchor=null;
      for(let i=0;i<9;i++){
        await call('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
        await call('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});
        const item=await evaluate(`({tag:document.activeElement.tagName,href:document.activeElement.getAttribute('href'),
          text:document.activeElement.textContent?.trim().slice(0,60),
          focusVisible:document.activeElement.matches(':focus-visible')})`);
        traversal.push(item);
        if(!anchor && item.href==='#approach'){
          const focusShot=await call('Page.captureScreenshot',{format:'png'});
          writeFileSync(output+'.focus.png',Buffer.from(focusShot.data,'base64'));
          await call('Input.dispatchKeyEvent',{type:'keyDown',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
          await call('Input.dispatchKeyEvent',{type:'keyUp',key:'Enter',code:'Enter',windowsVirtualKeyCode:13});
          await new Promise(r=>setTimeout(r,500));
          anchor=await evaluate(`({hash:location.hash,scrollY,target:!!document.querySelector(':target')})`);
        }
      }
      await evaluate(`history.replaceState(null,'',location.pathname);window.scrollTo({top:0,behavior:'instant'})`);
      await evaluate(`window.scrollTo({top:document.documentElement.scrollHeight*.55,behavior:'instant'})`);
      await new Promise(r=>setTimeout(r,450));
      const scrolled=await state();
      await call('Emulation.setEmulatedMedia',{features:[{name:'prefers-reduced-motion',value:'reduce'}]});
      await call('Page.reload',{ignoreCache:true});
      await new Promise(r=>setTimeout(r,900));
      const reduced=await state();
      const reducedHero=await evaluate(`(()=>{const a=window.__factoryHeroSamples||[];
        return {samples:a.length,distinctStyles:[...new Set(a.map(x=>x.opacity+' '+x.transform+' '+x.visibility))].length,
          first:a[0],last:a[a.length-1]}})()`);
      const reducedShot=await call('Page.captureScreenshot',{format:'png'});
      writeFileSync(output+'.reduced.png',Buffer.from(reducedShot.data,'base64'));
      writeFileSync(output+'.motion.json',JSON.stringify({initial,hero,hover,frames,keyboard,traversal,anchor,scrolled,reduced,reducedHero,
        webglDisabled:!!process.env.FACTORY_DISABLE_WEBGL},null,2));
      await call('Emulation.setEmulatedMedia',{features:[]});
      await call('Page.reload',{ignoreCache:true});
      await new Promise(r=>setTimeout(r,800));
    }
    if(process.env.FACTORY_BROWSER_METRICS){
      const result=await call('Runtime.evaluate',{returnByValue:true,expression:`(async()=>{
        const initial=window.scrollY;
        const height=document.documentElement.scrollHeight;
        const width=document.documentElement.scrollWidth;
        const viewport=[innerWidth,innerHeight];
        const controls=[...document.querySelectorAll('button,a[href],select,input,[tabindex]')];
        const focusable=controls.filter(e=>!e.disabled && e.tabIndex>=0 && e.getClientRects().length).length;
        const scrollbar=getComputedStyle(document.documentElement,'::-webkit-scrollbar').display;
        const scrollbarWidth=getComputedStyle(document.documentElement).scrollbarWidth;
        const viewportGap=innerWidth-document.documentElement.clientWidth;
        const filters=[];
        for(const select of document.querySelectorAll('select')){
          const old=select.value, next=[...select.options].find(o=>o.value!==old && !o.disabled);
          if(!next)continue;
          const before=document.body.innerHTML;
          select.value=next.value;select.dispatchEvent(new Event('change',{bubbles:true}));
          await new Promise(r=>setTimeout(r,350));
          filters.push({id:select.id,changedContent:document.body.innerHTML!==before});
          select.value=old;select.dispatchEvent(new Event('change',{bubbles:true}));
          await new Promise(r=>setTimeout(r,350));
        }
        const first=controls.find(e=>!e.disabled && e.tabIndex>=0 && e.getClientRects().length);
        first?.focus();const focusReached=!!first && document.activeElement===first;
        let booking=null;
        if(${process.env.FACTORY_BOOKING_PROBE === '1' ? 'true' : 'false'}){
          const day=document.querySelector('.day:not(:disabled)');
          day?.click();document.querySelector('.service')?.click();
          await new Promise(r=>setTimeout(r,300));
          document.querySelector('.slot:not(:disabled)')?.click();
          const name=document.querySelector('#name');if(name)name.value='Browser benchmark';
          const button=document.querySelector('#book');
          const enabled=!!button && !button.disabled;button?.click();
          await new Promise(r=>setTimeout(r,500));
          booking={daySelected:!!document.querySelector('.day[aria-pressed=true]'),
            enabled,message:document.querySelector('#message')?.textContent};
        }
        window.scrollTo({top:height,behavior:'instant'});await new Promise(r=>setTimeout(r,200));
        return {initial,height,width,viewport,focusable,focusReached,scrollbar,scrollbarWidth,viewportGap,filters,booking,afterScroll:window.scrollY};
      })()`,awaitPromise:true});
      writeFileSync(output+'.metrics.json',JSON.stringify(result.result.value,null,2));
      if(Number(width)<=760){
        const bottom=await call('Page.captureScreenshot',{format:'png'});
        writeFileSync(output+'.scrolled.png',Buffer.from(bottom.data,'base64'));
      }
    }
    ws.close();
  }finally{proc.kill()}
}
main().catch(()=>{process.exitCode=1});
