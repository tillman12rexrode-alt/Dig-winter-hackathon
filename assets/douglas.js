export default function({data}) {
  window.__digDouglasCleanup?.();
  document.querySelectorAll('.douglas-spotlight,.douglas-flyer').forEach(r=>r.remove());
  document.body.classList.add('douglas-active');
  const motion=matchMedia('(prefers-reduced-motion: reduce)');
  const ring=document.createElement('div');ring.className='douglas-spotlight';ring.setAttribute('aria-hidden','true');document.body.append(ring);
  let timer,flightTimer,frame,observer,scrolled=false,placed=false,avatar;
  const position=()=>{
    const target=document.querySelector('.st-key-'+data.target),guide=document.querySelector('.st-key-douglas_controls');
    if(!target || !guide)return;
    target.setAttribute('data-tour-id',data.target);target.style.scrollMarginTop='80px';
    if(!scrolled){scrolled=true;target.scrollIntoView({block:'start',behavior:'instant'});}
    const rect=target.getBoundingClientRect(),wide=innerWidth>=1050,bounds=guide.getBoundingClientRect();
    const top=Math.max(63,rect.top-5),bottom=Math.min(innerHeight-(wide?10:bounds.height+30),rect.bottom+5);
    ring.style.cssText=`left:${Math.max(5,rect.left-5)}px;top:${top}px;width:${Math.max(1,Math.min(innerWidth-10,rect.right+5)-Math.max(5,rect.left-5))}px;height:${Math.max(1,bottom-top)}px`;
    const gx=wide?innerWidth-334:Math.max(8,innerWidth-360),gy=wide?Math.max(80,Math.min(innerHeight-bounds.height-18,top+20)):innerHeight-bounds.height-8;
    guide.style.left=gx+'px';guide.style.top=gy+'px';guide.dataset.target=data.target;
    guide.classList.toggle('motion-off',motion.matches);
    if(!avatar){
      const art=guide.querySelector('.douglas-art');if(!art)return;
      avatar=document.createElement('div');avatar.className=art.className+' douglas-flyer';avatar.innerHTML=art.innerHTML;avatar.setAttribute('aria-hidden','true');document.body.append(avatar);
    }
    let ax=wide?gx+(bounds.width-128)/2:innerWidth<=600?gx+(bounds.width-128)/2:Math.max(8,gx-138);
    let ay=wide?gy-8:innerWidth<=600?gy+3:gy+28;
    // Only the five number callouts leave the dock. Find a clear side of the number.
    if(data.numberCallout){
      if(rect.right+138<innerWidth){ax=rect.right+8;ay=Math.max(62,top-18);}
      else if(rect.left-138>128){ax=rect.left-138;ay=Math.max(62,top-18);}
      else {ax=Math.max(140,Math.min(innerWidth-138,rect.right-132));ay=rect.bottom+10;}
    }
    avatar.style.left=ax+'px';avatar.style.top=ay+'px';
    avatar.classList.toggle('douglas-face-right',ax<rect.left);
    if(!placed){
      placed=true;guide.classList.remove('douglas-flying');
      const prior=window.__douglasAvatarPosition||{x:gx+80,y:gy};
      if(data.fly && !motion.matches){
        guide.classList.add('douglas-flying');avatar.classList.add('douglas-in-flight');
        avatar.style.transform=`translate(${prior.x-ax}px,${prior.y-ay}px)`;
        frame=requestAnimationFrame(()=>{avatar.style.transition='transform 600ms cubic-bezier(.2,.7,.25,1)';avatar.style.transform='translate(0,0)';});
        flightTimer=setTimeout(()=>{guide.classList.remove('douglas-flying');avatar?.classList.remove('douglas-in-flight');},600);
      }
    }
    window.__douglasAvatarPosition={x:ax,y:ay};
  };
  const ready=()=>{position();timer=setTimeout(position,100);};
  observer=new MutationObserver(()=>{if(!scrolled)ready();});observer.observe(document.querySelector('[data-testid="stMainBlockContainer"]')||document.body,{childList:true,subtree:true});
  window.addEventListener('resize',position);window.addEventListener('scroll',position,true);motion.addEventListener('change',position);ready();
  const cleanup=()=>{clearTimeout(timer);clearTimeout(flightTimer);cancelAnimationFrame(frame);observer.disconnect();window.removeEventListener('resize',position);window.removeEventListener('scroll',position,true);motion.removeEventListener('change',position);ring.remove();avatar?.remove();if(window.__digDouglasCleanup===cleanup){document.body.classList.remove('douglas-active');window.__digDouglasCleanup=null;}};
  window.__digDouglasCleanup=cleanup;return cleanup;
}
