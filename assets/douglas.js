export default function({data}) {
  window.__digDouglasCleanup?.();
  document.querySelectorAll('.douglas-spotlight,.douglas-flyer').forEach(r=>r.remove());
  document.body.classList.add('douglas-active');
  const motion=matchMedia('(prefers-reduced-motion: reduce)');
  const ring=document.createElement('div');ring.className='douglas-spotlight';ring.setAttribute('aria-hidden','true');document.body.append(ring);
  let timer,flightTimer,frame,observer,scrolled=false,placed=false,avatar;
  const position=()=>{
    const target=document.querySelector('[data-tour-id="'+data.target+'"]')||document.querySelector('.st-key-'+data.target),guide=document.querySelector('.st-key-douglas_controls');
    if(!target || !guide)return;
    target.setAttribute('data-tour-id',data.target);target.style.scrollMarginTop='80px';
    if(!scrolled){scrolled=true;const key=data.run+':'+data.step+':'+data.target;if(window.__digTourFocus!==key){target.scrollIntoView({block:'start',behavior:'instant'});window.__digTourFocus=key;}}
    const rect=target.getBoundingClientRect(),wide=innerWidth>=1150,bounds=guide.getBoundingClientRect();
    const gx=wide?innerWidth-bounds.width-24:Math.max(8,innerWidth-bounds.width-16);
    const top=Math.max(63,rect.top-5),gy=wide?Math.max(80,Math.min(innerHeight-bounds.height-18,top+20)):innerHeight-bounds.height-8;
    const overlapsGuide=rect.right>gx && rect.left<gx+bounds.width;
    const bottom=Math.min(overlapsGuide?gy-12:innerHeight-10,rect.bottom+5);
    ring.style.cssText=`left:${Math.max(5,rect.left-5)}px;top:${top}px;width:${Math.max(1,Math.min(innerWidth-10,rect.right+5)-Math.max(5,rect.left-5))}px;height:${Math.max(1,bottom-top)}px`;
    guide.style.left=gx+'px';guide.style.top=gy+'px';guide.dataset.target=data.target;
    guide.classList.toggle('motion-off',motion.matches);
    if(!avatar){
      const art=guide.querySelector('.douglas-art');if(!art)return;
      avatar=document.createElement('div');avatar.className=art.className+' douglas-flyer';avatar.innerHTML=art.innerHTML;avatar.setAttribute('aria-hidden','true');document.body.append(avatar);
    }
    // Prefer a clear side of the target, including the compact navigation margin.
    let ax=rect.right+8,ay=Math.max(62,top-18);
    const hitsGuide=x=>x<gx+bounds.width && x+128>gx && ay<gy+bounds.height && ay+142>gy;
    if(ax+128>innerWidth-8 || hitsGuide(ax))ax=rect.left-136;
    if(ax<8 || hitsGuide(ax)){
      ax=Math.max(8,Math.min(innerWidth-136,gx-136));
      ay=Math.max(62,Math.min(innerHeight-150,rect.bottom+10));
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
