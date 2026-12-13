const el = id => document.getElementById(id);
const drafts = new Map();
let active = null;
let dirty = false;
const parts = ['a1','a2','refs'];
for (let i=1;i<=30;i++) el('number').add(new Option(i,i));
try { el('group').value = localStorage.finlaw_group || ''; } catch {}

function choose() {
  if(active) drafts.set(active,parts.map(id=>el(id).value));
  const number=Number(el('number').value);
  active=number ? (number-1)%10+1 : null;
  el('intro').hidden=!!active;
  el('work').hidden=!active;
  el('status').textContent='';
  if(!active)return;
  el('variant').textContent='Вариант '+active;
  ['topic','q1','q2'].forEach((id,i)=>el(id).textContent=questions[active-1][i]);
  parts.forEach((id,i)=>el(id).value=drafts.get(active)?.[i]||'');
}
el('number').onchange=choose;
choose();
document.addEventListener('input',e=>{
  if(e.target.matches('textarea,input,select')){
    dirty ||= parts.some(id=>el(id).value);
    el('status').textContent='';
  }
});
window.addEventListener('beforeunload',event=>{
  if(dirty){event.preventDefault();event.returnValue=true;}
});

function buildDoc(bytes, data){
  const files=fflate.unzipSync(bytes);
  const path='word/document.xml';
  const xml=new DOMParser().parseFromString(fflate.strFromU8(files[path]),'application/xml');
  const ns=xml.documentElement.namespaceURI;
  function node(tag,attrs={},children=[]){
    const n=xml.createElementNS(ns,'w:'+tag);
    for (const [k,v] of Object.entries(attrs))n.setAttributeNS(ns,'w:'+k,v);
    n.append(...children);
    return n;
  }
  function run(text){
    const t=node('t');
    t.setAttribute('xml:space','preserve');
    t.textContent=text.replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\ufffe\uffff]/g,'');
    return node('r',{},[t]);
  }
  const paragraph=text=>node('p',{},[run(text)]);
  const p=[...xml.getElementsByTagNameNS(ns,'p')];
  function set(i,lines){
    for (const e of [...p[i].children])if(e.localName!=='pPr')e.remove();
    lines.forEach((s,j)=>{
      if(j)p[i].append(node('r',{},[node('br')]));
      p[i].append(run(s));
    });
  }
  set(3,['Вариант № '+data.variant]);
  set(4,['Студент 4 курса очной формы обучения',
         'Группа 5/23-'+(data.group||'____')+'     № по списку '+data.number,
         'ФИО '+(data.name||'________________')]);
  function table(rows){
    const count=Math.max(...rows.map(r=>r.length));
    const width=Math.floor(9100/count);
    const borders=['top','left','bottom','right','insideH','insideV'].map(k=>node(k,{val:'single',sz:4,color:'768996'}));
    const grid=Array.from({length:count},()=>node('gridCol',{w:width}));
    const t=node('tbl',{},[node('tblPr',{},[node('tblW',{w:width*count,type:'dxa'}),node('tblBorders',{},borders)]),node('tblGrid',{},grid)]);
    for(const row of rows){
      const tr=node('tr');
      for(let i=0;i<count;i++)tr.append(node('tc',{},[node('tcPr',{},[node('tcW',{type:'dxa',w:width})]),paragraph(row[i]||'')]));
      t.append(tr);
    }
    return t;
  }
  parts.forEach((id,k)=>{
    const caption=['Задание 1','Задание 2','Список использованных источников'][k];
    set(9+k,[caption+'     стр. ____']);
    const target=p[13+2*k];
    const result=[];
    let rows=[];
    function flush(){
      if(rows.length)result.push(table(rows));
      rows=[];
    }
    if(k<2)result.push(paragraph(questions[data.variant-1][k+1]));
    for(const line of data[id].split('\n')){
      const cells=line.trim().replace(/^\||\|$/g,'').split('|').map(v=>v.trim());
      if(k<2 && cells.length>=2 && cells.length<=8)rows.push(cells);
      else {flush();result.push(paragraph(line));}
    }
    flush();
    target.replaceWith(...result);
  });
  files[path]=fflate.strToU8(new XMLSerializer().serializeToString(xml));
  return fflate.zipSync(files);
}
async function save(draft){
  if(!active)return;
  const fields=['group','number','name',...parts];
  const data=Object.fromEntries(fields.map(id=>[id,el(id).value.trim()]));
  data.variant=active;
  const status=el('status');
  status.classList.add('alert');
  if(!draft){
    const missing=fields.find(id=>!data[id]);
    if(missing){
      const control=el(missing);
      control.setCustomValidity('Заполните это поле или скачайте черновик.');
      control.reportValidity();control.setCustomValidity('');return;
    }
  }
  try{
    const res=await fetch('answer.docx');
    if(!res.ok)throw Error();
    const bytes=buildDoc(new Uint8Array(await res.arrayBuffer()),data);
    const link=document.createElement('a');
    link.href=URL.createObjectURL(new Blob([bytes],{type:'application/vnd.openxmlformats-officedocument.wordprocessingml.document'}));
    link.download=(draft?'Черновик':'ФП')+'_5-23-'+(data.group||'Х')+'_№'+data.number+'_В'+data.variant+'.docx';
    link.click();
    setTimeout(()=>URL.revokeObjectURL(link.href),30000);
    status.classList.remove('alert');
    status.textContent=draft?'Черновик подготовлен. Продолжите работу в Word.':'Файл подготовлен. Проверьте его и сдайте через «Фемиду».';
    if(fields.every(id=>el(id).value.trim()===data[id]))dirty=[...drafts].some(([n,a])=>n!==active&&a.some(Boolean));
  }catch{status.textContent='Не удалось создать файл. Сохраните ответы в бланке Word или проверьте соединение и повторите скачивание.';}
}
el('draft').onclick=()=>save(true);
el('save').onclick=()=>save(false);

const service=new URL(el('office').href).origin;
let decision=null;
const identity=()=>({g:+el('group').value,n:+el('number').value,code:el('code').value.trim()});
function notice(text,error=false){
  for(const id of ['receipt','sent']){
    el(id).textContent=text;
    el(id).classList.toggle('alert',error);
  }
}
function reset(){decision=null;notice('')}
for(const id of ['group','number','code'])el(id).addEventListener('input',reset);
async function submit(send){
  const data=identity();
  const ids=['group','number','code',...(send?parts:[])];
  const missing=ids.find(id=>!el(id).value.trim());
  if(missing){el(missing).focus();el(missing).setCustomValidity('Заполните это поле.');el(missing).reportValidity();el(missing).setCustomValidity('');return}
  if(send){
    if(!confirm('Сдать работу преподавателю? Группа 5/23-'+data.g+', № '+data.n+', вариант '+active+'.'))return;
    Object.assign(data,{variant:active,version:decision},Object.fromEntries(parts.map(id=>[id,el(id).value.trim()])));
  }
  const lock=['group','number','code','check','send',...parts];
  lock.forEach(id=>el(id).disabled=true);
  notice(send?'Отправляем работу…':'Проверяем статус…');
  const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),30000);
  try{
    const res=await fetch(service+'/api/'+(send?'submit':'status'),{method:'POST',credentials:'omit',mode:'cors',redirect:'error',signal:controller.signal,body:JSON.stringify(data)});
    const r=await res.json();
    if(!res.ok&&r.error){notice(r.error,true);return}
    if(!res.ok||r.g!==data.g||r.n!==data.n||(send&&!r.id))throw Error();
    decision=r.version??null;
    if(!r.id){notice('Код верен. Работа ещё не сдана.');return}
    const at=new Date(r.created).toLocaleString('ru-RU',{timeZone:'Europe/Moscow'});
    const state=r.grade==null?'На проверке у преподавателя.':r.grade==='Доработка'?'Вернули на доработку. Исправьте ответы и сдайте повторно.':r.grade+' из 6 · '+(+r.grade>=3?'Зачтено':'Не зачтено');
    notice('Работа № '+r.id+' принята '+at+' (МСК). Попытка '+r.attempt+'.\n'+state+(r.note?'\n'+r.note:''));
  }catch{notice('Нет подтверждения от сервера. Сохраните ответы в Word и нажмите «Проверить статус», прежде чем повторять отправку. Если связи нет, сообщите преподавателю.',true)}
  finally{clearTimeout(timer);lock.forEach(id=>el(id).disabled=false)}
}
el('check').onclick=()=>submit(false);
el('send').onclick=()=>submit(true);
