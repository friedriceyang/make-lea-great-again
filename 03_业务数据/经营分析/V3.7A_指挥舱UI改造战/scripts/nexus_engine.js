/* ===== V7A NEXUS CORE 星际能源晶体引擎（纯 Canvas 2D，数据来自 DASH，不接虚构实时订单） ===== */
window.NexusCore=(function(){
  let raf=0,ctx=null,canvas=null,W=0,H=0,cx=0,cy=0;
  let particles=[],reds=[],rays=[],sparks=[],stars=[],ripples=[];
  let pulse=0,scale=1,targetScale=1,glow=0.3,rot=0,radar=0;
  let running=false,lastInject=0,lastRed=0,lastBig=0,mode='full';
  let cnt=0,amt=0,rep=0,cust=0,repNodes=12;

  function readMode(){return window.localStorage?(localStorage.getItem('nexus_motion')||'full'):'full';}
  function resize(){
    if(!canvas)return;
    const r=canvas.getBoundingClientRect();const dpr=Math.min(window.devicePixelRatio||1,2);
    W=r.width;H=r.height;canvas.width=W*dpr;canvas.height=H*dpr;
    ctx.setTransform(dpr,0,0,dpr,0,0);cx=W/2;cy=H/2;
  }
  function build(){
    const k=DASH.kpi||{};
    cnt=Number(k.valid_cnt||0);amt=Number(k.valid_amt||0);rep=Number(k.repurchase_cust||0);cust=Number(k.cust_cnt||0);
    targetScale=0.72+0.28*Math.min(1,cnt/2500);
    glow=0.25+0.55*Math.min(1,amt/10000000);
    repNodes=Math.max(4,Math.round((cust?rep/cust:0)*24));
    const rayN=mode==='low'?70:150;
    rays=[];for(let i=0;i<rayN;i++){const a=i/rayN*Math.PI*2;rays.push({a,len:.7+Math.random()*.5,gold:Math.random()<.3,off:Math.random()*Math.PI*2});}
    const starN=mode==='low'?50:120;
    stars=[];for(let i=0;i<starN;i++){stars.push({x:Math.random(),y:Math.random(),r:Math.random()*1.3+.3,tw:Math.random()*Math.PI*2,vx:(Math.random()-.5)*.0003});}
  }
  function inject(){
    const y=cy+(Math.random()-.5)*H*.5;
    particles.push({x:-10,y,tx:cx,ty:cy,t:0,dur:600+Math.random()*380,gold:Math.random()<.35});
  }
  function injectRed(){
    const a=Math.PI/2+(Math.random()-.5)*1.2;
    reds.push({x:cx,y:cy,a,r:10,v:.6+Math.random()*.5,life:1});
  }
  function drawCore(R){
    const g=ctx.createRadialGradient(0,0,R*0.1,0,0,R*1.35);
    g.addColorStop(0,`rgba(63,214,230,${0.22+glow*0.3})`);g.addColorStop(1,"rgba(63,214,230,0)");
    ctx.fillStyle=g;ctx.beginPath();ctx.arc(0,0,R*1.35,0,Math.PI*2);ctx.fill();
    const f=R*0.7;
    ctx.beginPath();ctx.moveTo(0,-f);ctx.lineTo(f*0.72,0);ctx.lineTo(0,f);ctx.lineTo(-f*0.72,0);ctx.closePath();
    ctx.fillStyle="rgba(63,214,230,.16)";ctx.fill();
    ctx.strokeStyle="rgba(126,231,196,.85)";ctx.lineWidth=1.4;ctx.stroke();
    ctx.beginPath();ctx.moveTo(0,-f);ctx.lineTo(f*0.72,0);ctx.lineTo(0,f);ctx.closePath();
    ctx.fillStyle="rgba(77,159,255,.22)";ctx.fill();
    ctx.beginPath();ctx.moveTo(0,-f);ctx.lineTo(-f*0.72,0);ctx.lineTo(0,f);ctx.closePath();
    ctx.fillStyle="rgba(155,140,255,.18)";ctx.fill();
    ctx.strokeStyle="rgba(126,231,196,.35)";ctx.lineWidth=0.8;
    ctx.beginPath();ctx.moveTo(0,-f);ctx.lineTo(0,f);ctx.moveTo(-f*0.72,0);ctx.lineTo(f*0.72,0);ctx.stroke();
    const core=ctx.createRadialGradient(0,0,0,0,0,f*0.32);
    core.addColorStop(0,`rgba(234,255,255,${0.55+glow*0.4})`);core.addColorStop(1,"rgba(63,214,230,0)");
    ctx.fillStyle=core;ctx.beginPath();ctx.arc(0,0,f*0.32,0,Math.PI*2);ctx.fill();
  }
  function frame(ts){
    if(!running)return;
    raf=requestAnimationFrame(frame);
    ctx.clearRect(0,0,W,H);
    rot+=0.0012;radar+=0.004;pulse*=0.94;
    scale+=(targetScale-scale)*0.03;
    const low=mode==='low';
    stars.forEach(s=>{s.x+=s.vx;if(s.x<0)s.x=1;if(s.x>1)s.x=0;const a=.22+.35*Math.abs(Math.sin(ts/1000+s.tw));ctx.fillStyle=`rgba(157,180,216,${a})`;ctx.beginPath();ctx.arc(s.x*W,s.y*H,s.r,0,Math.PI*2);ctx.fill();});
    const R=Math.min(W,H)*0.42*scale*(1+pulse*.12);
    if(!low){ctx.save();ctx.translate(cx,cy);ctx.rotate(radar);
      ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,R*1.45,-0.35,0);ctx.closePath();
      ctx.fillStyle="rgba(63,214,230,.06)";ctx.fill();
      ctx.strokeStyle="rgba(63,214,230,.25)";ctx.lineWidth=1;
      ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(R*1.45,0);ctx.stroke();ctx.restore();}
    rays.forEach(r=>{
      const ex=cx+Math.cos(r.a)*R*r.len,ey=cy+Math.sin(r.a)*R*r.len;
      const col=r.gold?"255,210,63":"63,214,230";
      const g=ctx.createLinearGradient(cx,cy,ex,ey);
      g.addColorStop(0,`rgba(${col},0)`);g.addColorStop(1,`rgba(${col},.5)`);
      ctx.strokeStyle=g;ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(cx,cy);ctx.lineTo(ex,ey);ctx.stroke();
      ctx.fillStyle=`rgba(${col},.8)`;ctx.beginPath();ctx.arc(ex,ey,1.3,0,Math.PI*2);ctx.fill();
    });
    const pMax=low?10:22,pInt=low?700:420;
    if(ts-lastInject>pInt&&particles.length<pMax){inject();lastInject=ts;}
    particles=particles.filter(p=>{
      p.t+=16/p.dur;p.x+=(p.tx-p.x)*0.06;p.y+=(p.ty-p.y)*0.06;
      const col=p.gold?"255,210,63":"126,231,196";
      ctx.fillStyle=`rgba(${col},.95)`;ctx.beginPath();ctx.arc(p.x,p.y,2,0,Math.PI*2);ctx.fill();
      if(p.t>=1){pulse=1;sparks.push({a:Math.random()*Math.PI*2,r:R*0.2*Math.random()});ripples.push({r:R*0.5,life:1,gold:p.gold});return false;}
      return true;
    });
    if(ts-lastRed>2600&&reds.length<8){injectRed();lastRed=ts;}
    reds=reds.filter(r=>{
      r.r+=r.v;r.life-=0.012;
      const x=cx+Math.cos(r.a)*r.r,y=cy+Math.sin(r.a)*r.r;
      ctx.fillStyle=`rgba(240,86,90,${Math.max(0,r.life)*.8})`;
      ctx.beginPath();ctx.arc(x,y,1.6,0,Math.PI*2);ctx.fill();
      return r.life>0;
    });
    if(!low&&ts-lastBig>3400){ripples.push({r:R*0.6,life:1,gold:true});lastBig=ts;}
    ripples=ripples.filter(r=>{r.r+=1.6;r.life-=0.02;
      ctx.strokeStyle=`rgba(${r.gold?"255,210,63":"126,231,196"},${Math.max(0,r.life)*.5})`;
      ctx.lineWidth=1.2;ctx.beginPath();ctx.arc(cx,cy,r.r,0,Math.PI*2);ctx.stroke();return r.life>0;});
    ctx.save();ctx.translate(cx,cy);
    [ {r:R*1.18,dash:[6,10],col:"63,214,230",off:rot},
      {r:R*1.36,dash:[3,14],col:"255,210,63",off:-rot*0.7} ].forEach(o=>{
      ctx.save();ctx.rotate(o.off);ctx.setLineDash(o.dash);ctx.strokeStyle=`rgba(${o.col},.4)`;ctx.lineWidth=1;
      ctx.beginPath();ctx.arc(0,0,o.r,0,Math.PI*2);ctx.stroke();ctx.setLineDash([]);
      ctx.fillStyle=`rgba(${o.col},.9)`;ctx.beginPath();ctx.arc(o.r,0,2,0,Math.PI*2);ctx.fill();ctx.restore();
    });
    ctx.save();ctx.rotate(-rot*0.5);ctx.strokeStyle="rgba(155,140,255,.35)";ctx.lineWidth=1;
    ctx.beginPath();ctx.arc(0,0,R*1.27,0,Math.PI*2);ctx.stroke();
    for(let i=0;i<repNodes;i++){const a=i/repNodes*Math.PI*2;
      ctx.fillStyle="rgba(155,140,255,.85)";ctx.beginPath();ctx.arc(Math.cos(a)*R*1.27,Math.sin(a)*R*1.27,1.6,0,Math.PI*2);ctx.fill();}
    ctx.restore();ctx.restore();
    ctx.save();ctx.translate(cx,cy);ctx.rotate(rot);drawCore(R);ctx.restore();
    sparks=sparks.filter(s=>{s.r+=0.4;if(s.r>R*0.6)return false;
      ctx.fillStyle="rgba(255,210,63,.7)";ctx.beginPath();ctx.arc(cx+Math.cos(s.a)*s.r,cy+Math.sin(s.a)*s.r,1.2,0,Math.PI*2);ctx.fill();return true;});
  }
  function countUp(el,target){
    if(!el)return;const dur=1100,t0=performance.now();
    (function step(ts){const p=Math.min(1,(ts-t0)/dur),e=1-Math.pow(1-p,3);
      el.textContent=Math.round(target*e);if(p<1)requestAnimationFrame(step);})(t0);
  }
  function drawStatic(){
    ctx.clearRect(0,0,W,H);const R=Math.min(W,H)*0.42*targetScale;
    ctx.save();ctx.translate(cx,cy);drawCore(R);ctx.restore();
  }
  function start(){
    canvas=document.getElementById("nexusCanvas");
    if(!canvas){running=false;return;}
    mode=readMode();
    ctx=canvas.getContext("2d");resize();build();
    countUp(document.getElementById("nexusCount"),cnt);
    if(mode==='off'){drawStatic();return;}
    running=true;lastInject=0;lastRed=0;lastBig=0;raf=requestAnimationFrame(frame);
  }
  function stop(){running=false;cancelAnimationFrame(raf);particles=[];reds=[];sparks=[];ripples=[];}
  function setMode(m){mode=m;if(window.localStorage)localStorage.setItem('nexus_motion',m);if(running){stop();start();}}
  function getMode(){return mode;}
  window.addEventListener("resize",()=>{if(running)resize();});
  return {start,stop,setMode,getMode};
})();
window.CrystalHero=window.NexusCore;
