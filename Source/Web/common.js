export const $=id=>document.getElementById(id)
export const all=(q,p=document)=>[...p.querySelectorAll(q)]
export const pad=(n,j=2)=>String(n).padStart(j,'0')
export const icon=k=>'<svg aria-hidden="true"><use href="#'+k+'"/></svg>'
export const escape=q=>String(q).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
export const limit=(v,a,b)=>Math.max(a,Math.min(b,v))
export function progress(el,v){
 if(v!=null)el.value=v
 el.style.setProperty('--pc',100*(el.value-el.min)/(el.max-el.min)+'%')
}
export const deg=v=>Math.abs(v)<.00008?'0.00°':(180*v/Math.PI).toFixed(2)+'°'
export const raw=(v,d=0)=>Number(v).toFixed(d)
export function show(id,b){$(id).hidden=!b}
export function active(btn,b){btn.classList.toggle('active',!!b);btn.setAttribute('aria-pressed',!!b)}
let toastId
export function toast(s){
 $('toast').textContent=s;show('toast',true);clearTimeout(toastId)
 toastId=setTimeout(()=>show('toast',false),2850)
}
