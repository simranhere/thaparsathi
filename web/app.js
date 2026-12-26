'use strict';
const el=id=>document.getElementById(id);
let guide,metrics,current,all=false,timer;
let preview=false;
function node(tag,text,cls=''){
 const n=document.createElement(tag);n.textContent=text;n.className=cls;return n;
}
function notify(message){
 clearTimeout(timer);el('toast').textContent=message;el('toast').hidden=false;
 timer=setTimeout(()=>el('toast').hidden=true,3500);
}
async function api(path,body,method=body?'POST':'GET'){
 if(preview&&path.startsWith('saved')){
  let items=JSON.parse(localStorage.getItem('sathi-saved')||'[]');
  if(method==='DELETE')items=items.filter(x=>x.id!==Number(path.split('/')[1]));
  if(method==='POST'&&!items.some(x=>x.question===body.question&&x.topic===body.topic))items.unshift({...body,id:Date.now()});
  if(method!=='GET')localStorage.setItem('sathi-saved',JSON.stringify(items));
  return items;
 }
 const r=await fetch('/api/'+path,{method,headers:{'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});
 const data=await r.json().catch(()=>({detail:'The service is unavailable. Please retry.'}));
 if(!r.ok)throw new Error(typeof data.detail==='string'?data.detail:'Please check your input.');
 return data;
}
function show(question,topic,kind,choices=[]){
 current={question,topic};el('answer').hidden=false;
 el('comparison').hidden=true;
 el('comparison').open=false;
 el('kind').textContent=kind;
 el('quoted').textContent='“'+question+'”';
 el('topic').textContent=topic||'Which service do you mean?';
 el('reply').textContent=topic?guide[topic][1]:'Add a few details or select the closest campus service.';
 el('resource').href=topic?guide[topic][0]:'#';
 el('resource').parentElement.hidden=!topic;
 el('bookmark').textContent='Save answer';
 el('vote').hidden=!topic||preview;
 el('choices').replaceChildren();
 if(!topic)for(const key of choices.length?choices:Object.keys(guide)){
  const btn=node('button',key);
  btn.onclick=()=>show(question,key,'Your selection');el('choices').append(btn);
 }
}
function reset(){el('question').value='';el('answer').hidden=true;current=null}
function reveal(){
 el('answer').focus({preventScroll:true});
 el('answer').scrollIntoView({block:'center'});
}
async function ask(q){
 if(!q.trim()||el('submit').disabled)return;
 el('question').value=q;el('submit').disabled=true;el('submit').textContent='Thinking…';
 try{
  const r=await api('ask',{question:q});
  show(q,r.topic,r.topic?'Suggested service':'Clarification',r.choices);
  el('comparison').hidden=false;
  el('compare').replaceChildren(node('p','Naive Bayes · '+(r.topic||'Clarify')),node('p','NumPy DNN · '+(r.neural||'No known words')));
  reveal();
 }catch(e){notify(e.message)}
 finally{el('submit').disabled=false;el('submit').textContent='Ask Sathi →'}
}
const drawings={
 Hostel:'M2 19V5m20 14V9H10v7m-8 0h20M2 9h5v4H2',
 Fees:'M3 5h17v15H3zM3 5l14-3v3m4 5h-7v5h7zm-5 2.5h.5',
 Academics:'M2 9l10-6 10 6-10 6zm4 3v6q6 5 12 0v-6m4-3v8',
 Attendance:'M8 5H4v16h16V5h-4M8 3h8v4H8zM8 14l3 3 5-6',
 Exams:'M3 5h18v16H3zM7 3v4m10-4v4M3 10h18M7 14h2m4 0h3M7 17h2',
 Library:'M2 5q5-2 10 1 5-3 10-1v14q-5-2-10 1-5-3-10-1zM12 6v14',
 Societies:'M9 11a4 4 0 1 0 0-8 4 4 0 1 0 0 8M2 21v-2a7 6 0 0 1 14 0v2m0-17a4 4 0 0 1 0 7m2 3q4 1 4 7',
 Placements:'M2 7h20v14H2zM8 7V3h8v4M2 12l10 2 10-2m-10 0v4',
 Support:'M12 21 3 12C-2 4 8 0 12 7c4-7 14-3 9 5z',
 Admissions:'M13 3h8v18h-8M2 12h14m-6-6 6 6-6 6'
};
function serviceIcon(key){
 const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
 const path=document.createElementNS(svg.namespaceURI,'path');
 svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');
 path.setAttribute('d',drawings[key]);svg.append(path);return svg;
}
const descriptions={
 Hostel:'Rooms, allotments and mess',Fees:'Payments and scholarships',Academics:'Credits, electives and classes',Attendance:'Absences and corrections',Exams:'MST, EST and results',Library:'Books and opening hours',Societies:'Clubs and campus events',Placements:'Internships and recruitment',Support:'TICC and counselling',Admissions:'Applications and eligibility'
};
function renderCards(){
 const search=el('filter').value.trim().toLowerCase();
 el('cards').replaceChildren();
 Object.keys(descriptions).forEach((key,i)=>{
  if(!(key+' '+descriptions[key]+' '+guide[key][1]).toLowerCase().includes(search))return;
  const card=node('button','','card');
  card.append(serviceIcon(key),node('span','↗','arrow'),node('strong',key),node('small',descriptions[key]));
  card.onclick=()=>{el('question').value='';show(descriptions[key],key,'Directory');reveal()};
  el('cards').append(card);
 });
 if(!el('cards').childElementCount)el('cards').append(node('p','No match. Try “exam” or “library”.'));
}
async function saved(){
 const items=await api('saved');
 el('count').textContent=items.length;
 el('collection').replaceChildren();
 if(!items.length)el('collection').append(node('p','Select Save on an answer to keep it here.'));
 for(const item of items){
  const box=node('div','','card');
  const open=node('button','View answer ↗'),remove=node('button','Remove');
  open.onclick=()=>{show(item.question,item.topic,'Saved answer');reveal()};
  remove.onclick=async()=>{await api('saved/'+item.id,null,'DELETE');await saved();notify('Answer removed')};
  box.append(node('span',item.topic),node('strong',item.question),open,remove);el('collection').append(box);
 }
}
function renderLab(){
 const sort=el('sort').value;
 el('runs').replaceChildren();
 const rows=[...metrics].sort((a,b)=>(a[sort]-b[sort])*(sort==='train_s'?1:-1));
 for(const r of rows.slice(0,all?rows.length:6)){
  const tr=node('tr','',r.model==='NB_Char'?'active':'');
  for(const value of [r.model,Number(r.val_f1).toFixed(3),Number(r.macro_f1).toFixed(3),(r.accuracy*100).toFixed(1)+'%',Number(r.train_s).toFixed(3)+' s'])tr.append(node('td',value));
  el('runs').append(tr);
 }
 el('more').textContent=all?'Show fewer ↑':'View all '+rows.length+' experiments ↓';
}
async function init(){
 const info=await api('info');
 ({guide,metrics}=info);
 preview=info.storage==='preview';
 if(preview){
  el('banner').textContent='Demo mode · Browser-only saves · Surveys and feedback unavailable';
  el('donate').hidden=true;
 }
 for(const key of Object.keys(guide))el('service').append(node('option',key));
 el('askform').onsubmit=e=>{e.preventDefault();ask(el('question').value)};
 document.querySelectorAll('.samples button').forEach(b=>b.onclick=()=>ask(b.textContent));
 el('reset').onclick=()=>{reset();el('question').focus()};
 el('bookmark').onclick=async()=>{
  const item=current;await api('saved',item);
  if(item===current)el('bookmark').textContent='✓ Saved';
  await saved();notify('Saved to your collection');
 };
 document.querySelectorAll('[data-vote]').forEach(b=>b.onclick=async()=>{
  await api('feedback',{topic:current.topic,helpful:b.dataset.vote==='yes'});notify('Feedback recorded');
 });
 document.querySelectorAll('.links a').forEach(link=>link.addEventListener('click',()=>{
  document.querySelectorAll('.links a').forEach(a=>a.classList.toggle('here',a===link));
 }));
 el('filter').oninput=renderCards;el('sort').onchange=renderLab;
 el('more').onclick=()=>{all=!all;renderLab()};
 el('donate').onclick=()=>{
  
  el('survey').reset();el('notice').textContent='';el('formbox').showModal();
 };
 el('close').onclick=()=>el('formbox').close();
 el('survey').onsubmit=async e=>{
  e.preventDefault();
  try{
   await api('contribute',{question:el('entry').value,topic:el('service').value,style:el('language').value,consent:el('consent').checked});
   el('formbox').close();notify('Question submitted for review');
  }catch(err){el('notice').textContent=err.message}
 };
 el('withdraw').onclick=async()=>{
  if(confirm('Remove all contributions from this browser from the database?')){
   await api('contribute',null,'DELETE');el('notice').textContent='Contributions removed from this database.';
  }
 };
 document.querySelector('a[href="#saved"]').onclick=()=>{el('saved').hidden=false};
 if(location.hash==='#saved')el('saved').hidden=false;
 reset();renderCards();renderLab();await saved();
 if(location.hash==='#saved')el('saved').scrollIntoView();
}
window.addEventListener('unhandledrejection',e=>notify(e.reason.message||'Please try again.'));
init().catch(()=>notify('Could not connect to ThaparSathi. Please reload the page.'));