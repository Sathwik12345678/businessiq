import {useEffect, useRef} from 'react';

// Projected solid geometry: a lightweight 3D illustration, not business data.
export default function BusinessScene({kind='sales', paused=false, className=''}) {
  const canvas = useRef(null);
  useEffect(() => {
    const c=canvas.current, ctx=c.getContext('2d');
    if (!ctx) return;
    const motion=window.matchMedia('(prefers-reduced-motion: reduce)');
    let width=0,height=0,raf=0,visible=false,time=0,last=0,pointer=0;
    function draw() {
      if (!width || !height) return;
      ctx.clearRect(0,0,width,height);
      const angle=.65+pointer*.3+Math.sin(time*.25)*.07;
      const scale=Math.min(width/8,height/6);
      const project=([x,y,z])=>[width*.5+(x*Math.cos(angle)-z*Math.sin(angle))*scale,height*.64+(x*Math.sin(angle)+z*Math.cos(angle))*scale*.4-y*scale];
      const stroke=(points,color,dash=[])=>{ctx.beginPath();points.map(project).forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.strokeStyle=color;ctx.lineWidth=1.5;ctx.setLineDash(dash);ctx.stroke();ctx.setLineDash([])};
      for(let i=-3;i<=3;i++){stroke([[i,0,-3],[i,0,3]],'#8aa89b24');stroke([[-3,0,i],[3,0,i]],'#8aa89b24');}
      const faces=[];
      function box(x,z,h,w=.65,color='mint',base=0){
        const colors=color==='mint'?['#326e61','#559c86','#a8f0cd']:color==='gold'?['#756345','#b49a69','#eddbb1']:['#253e45','#41616a','#71929b'];
        const v=[[-w/2,base,-w/2],[w/2,base,-w/2],[w/2,base,w/2],[-w/2,base,w/2],[-w/2,base+h,-w/2],[w/2,base+h,-w/2],[w/2,base+h,w/2],[-w/2,base+h,w/2]].map(([a,b,d])=>[a+x,b,d+z]);
        [[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]].forEach((idx,i)=>faces.push({points:idx.map(j=>project(v[j])),depth:idx.reduce((sum,j)=>sum+v[j][0]*Math.sin(angle)+v[j][2]*Math.cos(angle)-v[j][1]*.01,0)/4,color:colors[i===4?2:i%2]}));
      }
      if(kind==='inventory') {
        for(let row=0;row<3;row++)for(let col=0;col<3;col++){
          const layers=col===2?1:row===1?3:2;
          for(let level=0;level<layers;level++)box((col-1)*1.3,(row-1)*1.3,.7,.9,col===2?'gold':'mint',level*.8);
        }
      } else if(kind==='flow') {
        box(-2,1,.55,1.2,'slate');box(0,0,1.2,1.2);box(2,-1,2,1.2,'gold');
        stroke([[-2,.3,1],[0,.3,1],[0,.3,0],[2,.3,0],[2,.3,-1]],'#a8f0cd');
      } else {
        const hs=kind==='forecast'?[.7,.95,.85,1.3,1.6,2,2.5]:[.65,1.1,.9,1.8,1.5,2.6];
        hs.forEach((h,i)=>box(-2.5+i*.82,0,h,.54,kind==='forecast'&&i>3?'gold':'mint'));
      }
      faces.sort((a,b)=>a.depth-b.depth).forEach(f=>{ctx.beginPath();f.points.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();ctx.fillStyle=f.color;ctx.fill();ctx.strokeStyle='#d8f9eb22';ctx.lineWidth=.7;ctx.stroke()});
      if(kind==='sales'||kind==='forecast') {
        const points=[[-2.5,.9,-.4],[-1.7,1.3,-.4],[-.9,1.15,-.4],[-.1,2,-.4],[.7,1.8,-.4],[1.6,2.9,-.4]];
        stroke(points,kind==='forecast'?'#eddbb1':'#cbffe3',kind==='forecast'?[5,6]:[]);
        points.map(project).forEach(([x,y])=>{ctx.beginPath();ctx.arc(x,y,3,0,Math.PI*2);ctx.fillStyle='#e4fff1';ctx.fill()});
      }
    }
    function tick(now){raf=0;if(!visible||document.hidden||paused||motion.matches)return;time+=Math.min((now-last)/1000,.04);last=now;draw();raf=requestAnimationFrame(tick)}
    function sync(){cancelAnimationFrame(raf);raf=0;draw();if(visible&&!document.hidden&&!paused&&!motion.matches){last=performance.now();raf=requestAnimationFrame(tick)}}
    const resize=new ResizeObserver(()=>{const r=c.getBoundingClientRect();width=r.width;height=r.height;const dpr=Math.min(devicePixelRatio||1,2);c.width=Math.round(width*dpr);c.height=Math.round(height*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);sync()});
    const observer=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;sync()});
    const move=e=>{if(motion.matches||paused)return;pointer=(e.clientX-c.getBoundingClientRect().left)/width-.5;draw()};
    const reset=()=>{pointer=0;draw()};
    resize.observe(c);observer.observe(c);c.addEventListener('pointermove',move);c.addEventListener('pointerleave',reset);motion.addEventListener('change',sync);document.addEventListener('visibilitychange',sync);
    return()=>{cancelAnimationFrame(raf);resize.disconnect();observer.disconnect();c.removeEventListener('pointermove',move);c.removeEventListener('pointerleave',reset);motion.removeEventListener('change',sync);document.removeEventListener('visibilitychange',sync)};
  },[kind,paused]);
  return <div className={'business-scene '+className} aria-hidden="true"><canvas ref={canvas}/></div>;
}
