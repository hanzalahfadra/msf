{
const forms=[...document.querySelectorAll('.trip')],d=new Date();
const today=[d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
const draw=f=>{
  const v=n=>f.elements[n].value.trim();
  const day=v('date')&&new Date(v('date')+'T12:00').toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long'});
  const n=Math.min(8,Math.max(1,parseInt(v('people'))||1));
  const m=`Hi MSF, I’d like to book: ${v('kind').toLowerCase().replace(/s$/,'')}, from ${v('from')||'…'} to ${v('to')||'…'}${day?', '+day:''}${v('time')?' at '+v('time'):''}, ${n} passenger${n>1?'s':''}.${v('notes')?' '+v('notes'):''}`;
  f.querySelector('.msg').textContent=m;
  f.querySelector('.send').href='sms:+447932387760?&body='+encodeURIComponent(m);
};
const pick=k=>forms.forEach(f=>{f.elements.kind.value=k;draw(f)});
for(const f of forms){
  f.elements.date.min=today;
  const err=f.querySelector('.err');
  for(const t of ['input','change'])f.addEventListener(t,()=>{draw(f);err.hidden=true});
  f.addEventListener('submit',e=>e.preventDefault());
  f.querySelector('.send').addEventListener('click',e=>{
    const miss=[['from','a pick-up'],['to','a destination'],['date','a date'],['time','a time']].filter(x=>!f.elements[x[0]].value.trim());
    if(!miss.length)return;
    e.preventDefault();err.textContent='Please add '+miss.map(x=>x[1]).join(', ').replace(/, ([^,]*)$/,' and $1')+'.';err.hidden=false;f.elements[miss[0][0]].focus();
  });
  draw(f);
}
const menu=document.querySelector('.menu');
document.addEventListener('click',e=>{
  const a=e.target.closest('a');
  if(a?.dataset.kind){pick(a.dataset.kind);try{sessionStorage.setItem('msf-kind',a.dataset.kind)}catch{}}
  if(a||!e.target.closest('.menu'))menu.open=false;
});
document.addEventListener('keydown',e=>{if(e.key==='Escape')menu.open=false});
try{const k=sessionStorage.getItem('msf-kind');if(k)pick(k)}catch{}
const views=[...document.querySelectorAll('[data-page]')];
if(views.length){
  const show=()=>{
    const id=location.hash.slice(1),v=views.find(x=>x.dataset.page===id)||views[0];
    for(const x of views)x.hidden=x!==v;
    document.querySelectorAll('header a').forEach(a=>a.getAttribute('href')==='#'+v.dataset.page?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
    scrollTo(0,0);
  };
  addEventListener('hashchange',show);show();
}
}