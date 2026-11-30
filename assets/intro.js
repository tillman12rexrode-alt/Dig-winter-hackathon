export default function(component) {
  const root = component.parentElement.querySelector('.dig-intro');
  if (!root || root.dataset.ready) return;
  window.__digIntroCleanup?.();
  root.dataset.ready = 'true';
  // Portal the cinematic above Streamlit's clipped main/side navigation layers.
  document.body.appendChild(root);
  const canvas = root.querySelector('canvas'), ctx = canvas.getContext('2d');
  const skip = root.querySelector('.dig-intro-skip');
  const replay = component.parentElement.querySelector('.dig-replay-intro');
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  const key = 'dig-cinematic-v1';
  let frame, started, previous, pattern, width, height, ratio, returnFocus, running = false;
  const clamp = x => Math.max(0, Math.min(1, x));
  const ease = x => {x = clamp(x); return x*x*(3-2*x);};
  const readSeen = () => {try {return localStorage.getItem(key);} catch {return false;}};
  const finish = () => {
    cancelAnimationFrame(frame); running = false; root.hidden = true;
    document.documentElement.classList.remove('dig-intro-playing');
    try {localStorage.setItem(key, 'seen');} catch { /* Storage is optional. */ }
    document.removeEventListener('keydown', keyboard);
    if (returnFocus && document.contains(returnFocus)) returnFocus.focus({preventScroll:true});
  };
  const keyboard = event => {
    if (event.key === 'Escape') finish();
    if (event.key === 'Tab') {event.preventDefault(); skip.focus();}
  };
  function resize() {
    width = innerWidth; height = innerHeight; ratio = Math.min(devicePixelRatio || 1, 1.5);
    canvas.width = width*ratio; canvas.height = height*ratio;
    ctx.setTransform(ratio,0,0,ratio,0,0);
    // Deterministic mineral grain, generated once per viewport, without image requests.
    const tile = document.createElement('canvas'); tile.width = tile.height = 320;
    const tc = tile.getContext('2d'), data = tc.createImageData(320,320);
    let seed = 19;
    for (let i=0;i<data.data.length;i+=4) {
      seed = (seed*16807)%2147483647;
      const n = seed/2147483647, grain = n>.975 ? 30 : n*17;
      data.data[i] = 45+grain; data.data[i+1] = 35+grain*.8;
      data.data[i+2] = 29+grain*.65; data.data[i+3] = 255;
    }
    tc.putImageData(data,0,0);
    const random = () => {seed=(seed*16807)%2147483647;return seed/2147483647;};
    for(let i=0;i<950;i++) {
      const x=random()*320,y=random()*320,r=.7+random()*5;
      tc.beginPath();
      for(let j=0;j<5;j++) {
        const a=j*Math.PI*2/5,rr=r*(.6+random()*.4);
        const px=x+Math.cos(a)*rr,py=y+Math.sin(a)*rr*.7;
        j?tc.lineTo(px,py):tc.moveTo(px,py);
      }
      tc.closePath();tc.fillStyle=i%3?'rgba(17,12,8,.3)':'rgba(137,107,77,.16)';tc.fill();
      tc.strokeStyle='rgba(145,117,88,.10)';tc.lineWidth=.5;tc.stroke();
    }
    pattern = ctx.createPattern(tile,'repeat');
  }
  function drill(time, tilt, size, cx, cy, target = ctx) {
    const faces=[], turn=time*8.4, rz=Math.PI/4, ca=Math.cos(tilt), sa=Math.sin(tilt);
    function point(x,y,z) {
      const xx=x*ca+z*sa, zz=-x*sa+z*ca;
      const px=xx*Math.cos(rz)-y*Math.sin(rz), py=xx*Math.sin(rz)+y*Math.cos(rz);
      const k=size/(1+zz/7); return [cx+px*k,cy+py*k,zz];
    }
    const ring=(t,a,r)=>point(r*Math.cos(a+turn),r*Math.sin(a+turn),(t-.5)*2.65);
    const add=(p,color)=>faces.push({p,color,depth:p.reduce((s,v)=>s+v[2],0)/p.length});
    for(let j=0;j<40;j++) {
      const a=j*Math.PI/20, b=(j+1)*Math.PI/20;
      const c=Math.round(92+34*Math.cos(a+turn-1));
      add([point(0,0,-1.325),ring(1,a,.48),ring(1,b,.48)],`rgb(${c},${c+4},${c+10})`);
      add([ring(1,a,.32),ring(1,b,.32),ring(1.28,b,.32),ring(1.28,a,.32)],'#555c66');
    }
    for(let i=0;i<240;i++) {
      const t=i/240,u=(i+1)/240,a=t*Math.PI*9.2,b=u*Math.PI*9.2;
      const c=Math.round(190+48*Math.cos(a+turn-.8));
      add([ring(t,a,.48*t),ring(t,a,.78*t+.018),ring(u,b,.78*u+.018),ring(u,b,.48*u)],`rgb(${c},${c+3},${Math.min(255,c+9)})`);
      add([ring(t,a,.78*t+.018),ring(t-.009,a,.78*t+.018),ring(u-.009,b,.78*u+.018),ring(u,b,.78*u+.018)],'#646b75');
    }
    faces.sort((a,b)=>b.depth-a.depth);
    faces.forEach(({p,color})=>{target.beginPath();p.forEach(([x,y],i)=>i?target.lineTo(x,y):target.moveTo(x,y));target.closePath();target.fillStyle=color;target.fill();});
  }
  function render(now) {
    if (!running || !root.isConnected) {finish(); return;}
    if (now-previous<30) {frame=requestAnimationFrame(render);return;}
    previous=now;
    const t=(now-started)/1000, cx=width*.5, cy=height*.49;
    ctx.fillStyle=pattern;ctx.fillRect(0,0,width,height);
    const shade=ctx.createRadialGradient(cx,cy,30,cx,cy,Math.max(width,height)*.7);
    shade.addColorStop(0,'rgba(100,71,44,.12)');shade.addColorStop(1,'rgba(5,4,3,.85)');
    ctx.fillStyle=shade;ctx.fillRect(0,0,width,height);
    const bite=ease((t-1.6)/1.5), reveal=ease((t-3.35)/1.55);
    // The cutting point enters the earth; its opening expands into the actual app canvas.
    if (bite>0) {
      const hole=18+72*bite;
      ctx.save();ctx.translate(cx,cy);ctx.scale(1, .6+.4*bite);
      ctx.shadowColor='#0b0806';ctx.shadowBlur=35;
      ctx.beginPath();ctx.arc(0,0,hole,0,Math.PI*2);ctx.fillStyle='#100c09';ctx.fill();ctx.restore();
      for(let i=0;i<55;i++) {
        const angle=i*2.399+t*(i%2?.17:-.13), radius=hole+((i*37)%150)*bite;
        const x=cx+Math.cos(angle)*radius,y=cy+Math.sin(angle)*radius*.7;
        ctx.fillStyle=`rgba(164,126,89,${(1-reveal)*.55})`;
        ctx.beginPath();ctx.ellipse(x,y,1+(i%4),1+(i%3),angle,0,7);ctx.fill();
      }
    }
    if (t<3.6) {
      const tilt=.98*(1-ease((t-1.45)/1.35));
      const size=Math.min(width*.24,height*.32)*(1-.94*ease((t-2)/1.6));
      ctx.save();ctx.globalAlpha=1-ease((t-3.1)/.5);
      drill(t,tilt,size,cx,cy-25*(1-bite));ctx.restore();
    }
    if (reveal>0) {
      ctx.beginPath();ctx.arc(cx,cy,Math.hypot(width,height)*reveal,0,Math.PI*2);
      ctx.fillStyle='#f7f9fc';ctx.fill();
    }
    root.classList.toggle('dig-intro-light',t>4.1);
    root.classList.toggle('dig-intro-words',t>4.6);
    root.classList.toggle('dig-intro-exit',t>6.3);
    if (t>=7) {finish();return;}
    frame=requestAnimationFrame(render);
  }
  function play() {
    try {localStorage.setItem(key, 'seen');} catch { /* Storage may be unavailable. */ }
    if (reduced.matches) {finish();return;}
    cancelAnimationFrame(frame);returnFocus=document.activeElement;
    root.classList.remove('dig-intro-light','dig-intro-words','dig-intro-exit');
    resize();root.hidden=false;running=true;
    document.documentElement.classList.add('dig-intro-playing');
    root.focus({preventScroll:true});document.addEventListener('keydown',keyboard);
    started=performance.now();previous=0;frame=requestAnimationFrame(render);
  }
  const hero = component.parentElement.querySelector('.dig-hero-object');
  const heroCanvas = hero.querySelector('.dig-hero-drill');
  const heroCtx = heroCanvas.getContext('2d');
  let heroFrame, heroPrevious = 0, heroVisible = false, heroAngle = 0, heroW = 0, heroH = 0;
  function heroSize() {
    const box = hero.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1,1.5);
    heroW = box.width;heroH = box.height;
    heroCanvas.width = heroW*dpr;heroCanvas.height = heroH*dpr;
    heroCtx.setTransform(dpr,0,0,dpr,0,0);
  }
  function heroDraw(now) {
    heroFrame = null;
    if (!hero.isConnected) return;
    const elapsed = heroPrevious ? Math.min(now-heroPrevious,100) : 0;
    if (elapsed >= 40 || !heroPrevious) {
      if (!reduced.matches && !running && !document.hidden) heroAngle += elapsed*.00026;
      heroPrevious = now;
      heroCtx.clearRect(0,0,heroW,heroH);
      drill(heroAngle/8.4,.98,Math.min(heroW*.37,heroH*.32),heroW*.5,heroH*.48,heroCtx);
    }
    if (heroVisible && !reduced.matches && !document.hidden) heroFrame=requestAnimationFrame(heroDraw);
  }
  function heroResume() {
    cancelAnimationFrame(heroFrame);heroPrevious=0;
    heroDraw(performance.now());
  }
  const heroResize = new ResizeObserver(() => {heroSize();heroResume();});
  const heroObserver = new IntersectionObserver(entries => {
    heroVisible=entries[0].isIntersecting;
    if (heroVisible) heroResume();else cancelAnimationFrame(heroFrame);
  });
  const visibility = () => {if (document.hidden) cancelAnimationFrame(heroFrame);else if(heroVisible) heroResume();};
  heroSize();heroDraw(performance.now());heroCanvas.hidden=false;hero.classList.add('dig-drill-live');
  heroResize.observe(hero);heroObserver.observe(hero);
  document.addEventListener('visibilitychange',visibility);
  const startMethod=component.parentElement.querySelector('.dig-start-method');
  const skipMethod=component.parentElement.querySelector('.dig-skip-method');
  const beginMethod=()=>component.setTriggerValue('start_method',true);
  const leaveMethod=()=>{component.setTriggerValue('skip_method',true);document.querySelector('#research-desk')?.scrollIntoView();};
  startMethod?.addEventListener('click',beginMethod);skipMethod?.addEventListener('click',leaveMethod);
  skip.addEventListener('click',finish);replay?.addEventListener('click',play);
  const onResize = () => {if(running) resize();};
  const onReduced = () => {if(reduced.matches) finish();heroResume();};
  window.addEventListener('resize',onResize);
  reduced.addEventListener('change',onReduced);
  if (!readSeen()) play();
  const cleanup = () => {
    cancelAnimationFrame(frame);cancelAnimationFrame(heroFrame);running=false;
    heroResize.disconnect();heroObserver.disconnect();
    document.removeEventListener('visibilitychange',visibility);
    document.documentElement.classList.remove('dig-intro-playing');
    document.removeEventListener('keydown',keyboard);
    window.removeEventListener('resize',onResize);
    reduced.removeEventListener('change',onReduced);
    skip.removeEventListener('click',finish);replay?.removeEventListener('click',play);
    startMethod?.removeEventListener('click',beginMethod);skipMethod?.removeEventListener('click',leaveMethod);
    root.remove();
  };
  window.__digIntroCleanup=cleanup;
  return cleanup;
}
