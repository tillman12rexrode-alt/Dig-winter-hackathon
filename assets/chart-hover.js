export default function() {
  window.__digHoverCleanup?.();
  const clip=plot=>{
    const layer=plot.querySelector('.hoverlayer'),drag=plot.querySelector('.nsewdrag');
    const svg=layer?.ownerSVGElement;if(!svg || !drag)return;
    const box=drag.getBoundingClientRect(),matrix=svg.getScreenCTM()?.inverse();if(!matrix)return;
    const start=new DOMPoint(box.left,box.top).matrixTransform(matrix),end=new DOMPoint(box.right,box.bottom).matrixTransform(matrix);
    let path=svg.querySelector('.dig-hover-clip');
    if(!path){path=document.createElementNS('http://www.w3.org/2000/svg','clipPath');path.classList.add('dig-hover-clip');path.id='dig-hover-'+(window.__digClipId=(window.__digClipId||0)+1);path.append(document.createElementNS('http://www.w3.org/2000/svg','rect'));let defs=svg.querySelector('defs');if(!defs){defs=document.createElementNS('http://www.w3.org/2000/svg','defs');svg.prepend(defs);}defs.append(path);}
    const rect=path.firstElementChild;
    for(const [name,value] of Object.entries({x:start.x,y:start.y,width:end.x-start.x,height:end.y-start.y}))rect.setAttribute(name,String(value));
    layer.setAttribute('clip-path',`url(#${path.id})`);
  };
  const enter=e=>{const plot=e.target.closest?.('.js-plotly-plot');if(plot&&!plot.contains(e.relatedTarget))clip(plot);};
  const leave=e=>{const plot=e.target.closest?.('.js-plotly-plot');if(plot&&!plot.contains(e.relatedTarget))plot.querySelector('.hoverlayer')?.replaceChildren();};
  document.addEventListener('mouseover',enter);document.addEventListener('mouseout',leave);
  const cleanup=()=>{document.removeEventListener('mouseover',enter);document.removeEventListener('mouseout',leave);};
  window.__digHoverCleanup=cleanup;return cleanup;
}
