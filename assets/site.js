// Gallery filters
const g=document.getElementById("gallery");
if(g){
  const st={medium:"all",artist:"all",status:"all"},cards=[...g.children],empty=document.getElementById("empty");
  document.querySelectorAll(".chip").forEach(b=>b.addEventListener("click",()=>{
    const f=b.dataset.f;st[f]=b.dataset.v;
    document.querySelectorAll(`.chip[data-f="${f}"]`).forEach(x=>x.setAttribute("aria-pressed",x===b));
    let n=0;cards.forEach(c=>{const ok=Object.entries(st).every(([k,v])=>v==="all"||c.dataset[k]===v);c.hidden=!ok;n+=ok});
    empty.hidden=n>0;
  }));
}
