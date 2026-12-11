/* Project management teaching portal. Student drafts remain in the browser. */
(() => {
  'use strict';
  const allowedGroups = ['gias','gp','up','uppik'];
  const groupLabels = {gias:'ГИАС',gp:'ГП',up:'УП',uppik:'УППиК'};
  const params = new URLSearchParams(location.search);
  let group = allowedGroups.includes(params.get('group')) ? params.get('group') : (allowedGroups.includes(document.body.dataset.defaultGroup) ? document.body.dataset.defaultGroup : 'gias');
  const storage = {
    read(key) { try { return localStorage.getItem(key); } catch { return null; } },
    write(key,value) { try { localStorage.setItem(key,value); return true; } catch { return false; } },
    remove(key) { try { localStorage.removeItem(key); return true; } catch { return false; } }
  };
  function setText(selector, text) { document.querySelectorAll(selector).forEach(el => {el.textContent = text;}); }
  function updateGroupLinks() {
    document.querySelectorAll('[data-group-link]').forEach(a => {
      const base = a.dataset.groupBase || a.getAttribute('href'); a.dataset.groupBase=base;
      const url = new URL(base,location.href);
      if(url.pathname.endsWith('/seminar.html') && group==='gias')url.pathname=url.pathname.replace(/seminar\.html$/,'seminar-gias-1.html');
      url.searchParams.set('group',group); a.setAttribute('href',url.pathname.split('/').pop()+url.search+url.hash);
    });
    setText('[data-group-label]', groupLabels[group]);
    document.querySelectorAll('[data-variant]').forEach(el => {el.hidden = el.dataset.variant !== group;});
    document.querySelectorAll('[data-group-select]').forEach(select => { select.value=group; });
  }
  updateGroupLinks();
  document.querySelectorAll('[data-group-select]').forEach(select => select.addEventListener('change', () => {
    group = allowedGroups.includes(select.value) ? select.value : 'gias';
    const url = new URL(location.href); url.searchParams.set('group',group); history.replaceState(null,'',url);
    updateGroupLinks();
    window.dispatchEvent(new CustomEvent('pmgroupchange'));
  }));

  // Keep the printable view useful with all sections expanded, and restore the screen state afterwards.
  let openBeforePrint = [];
  window.addEventListener('beforeprint',()=>{
    openBeforePrint = [...document.querySelectorAll('details')].filter(el=>el.open);
    document.querySelectorAll('details').forEach(el=>{el.open=true;});
    document.querySelectorAll('textarea').forEach(el=>{
      if(el.closest('[hidden]'))return;
      const value=document.createElement('div');value.className='print-value print-only';value.textContent=el.value || '__________________________________________________';
      el.after(value);el.classList.add('no-print');
    });
  });
  window.addEventListener('afterprint',()=>{
    document.querySelectorAll('details').forEach(el=>{el.open=openBeforePrint.includes(el);});
    document.querySelectorAll('.print-value').forEach(el=>el.remove());
    document.querySelectorAll('textarea').forEach(el=>el.classList.remove('no-print'));
  });
  document.querySelectorAll('[data-print]').forEach(button=>button.addEventListener('click',()=>window.print()));

  // A deliberately local timer; its state is never represented as a scheduled event.
  document.querySelectorAll('[data-timer]').forEach(timer=>{
    const input=timer.querySelector('input');const output=timer.querySelector('output');const start=timer.querySelector('[data-start]');const reset=timer.querySelector('[data-reset]');
    let remaining=Number(input.value)*60, deadline=0, interval=null;
    const draw=()=>{output.textContent=String(Math.floor(remaining/60)).padStart(2,'0')+':'+String(remaining%60).padStart(2,'0');};
    const pause=()=>{if(interval){remaining=Math.max(0,Math.ceil((deadline-Date.now())/1000));clearInterval(interval);interval=null;}start.textContent='Старт';draw();};
    start.addEventListener('click',()=>{
      if(interval){pause();return;}
      if(remaining<=0){remaining=Math.min(80,Math.max(1,Number(input.value)||10))*60;}
      deadline=Date.now()+remaining*1000;start.textContent='Пауза';
      interval=setInterval(()=>{remaining=Math.max(0,Math.ceil((deadline-Date.now())/1000));draw();if(!remaining){pause();timer.querySelector('[data-timer-status]').textContent='Этап завершён. Перейдите к следующему заданию.';}},250);
    });
    reset.addEventListener('click',()=>{pause();remaining=Math.min(80,Math.max(1,Number(input.value)||10))*60;input.value=remaining/60;timer.querySelector('[data-timer-status]').textContent='';draw();});
    input.addEventListener('change',()=>{pause();remaining=Math.min(80,Math.max(1,Number(input.value)||10))*60;input.value=remaining/60;draw();});
    draw();
  });

  function download(name, text, type='text/plain;charset=utf-8') {
    const blob = new Blob([text],{type});const url=URL.createObjectURL(blob);
    const a=document.createElement('a');a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
  }
  const escapeHtml = text => String(text).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const form=document.querySelector('[data-workbook]');
  if(form){
    const fields=[...form.querySelectorAll('[data-field]')];
    const team=document.querySelector('[data-team]');
    const name=document.querySelector('[data-author]');
    if (/^[1-5]$/.test(params.get('team'))) team.value=params.get('team');
    const section=document.getElementById(location.hash.slice(1));
    if(section?.matches('details[data-answer-section]')) {
      form.querySelectorAll('details').forEach(item=>{item.open=item===section;});
      section.scrollIntoView();
    }
    let activeKey='',savedFields={};
    const key=()=>`pm-course-2026-v1:${group}:${team.value}`;
    function status(message){setText('[data-save-status]',message);}
    function payload(){return {schema:'pm-course-2026-v1',group,team:team.value,author:name.value,updatedAt:new Date().toISOString(),fields:Object.fromEntries(fields.map(el=>[el.dataset.field,el.value]))};}
    function updateCompletion(){
      const total=fields.length,filled=fields.filter(el=>el.value.trim()).length;
      setText('[data-completion]',`Заполнено полей: ${filled} из ${total}`);
      form.querySelectorAll('details').forEach(el=>{const f=[...el.querySelectorAll('[data-field]')];const label=el.querySelector('[data-section-completion]');if(label)label.textContent=`${f.filter(i=>i.value.trim()).length}/${f.length}`;});
    }
    function save(){
      const data=payload();savedFields=data.fields;
      const ok=storage.write(activeKey,JSON.stringify(data));
      status(ok ? 'Черновик сохранён на этом устройстве. Для передачи преподавателю скачайте работу.' : 'Браузер не разрешил сохранение. Скачайте работу, чтобы не потерять записи.');
      updateCompletion();
    }
    function load(){
      activeKey=key();let data=null;
      try{data=JSON.parse(storage.read(activeKey)||'null');}catch{data=null;}
      fields.forEach(el=>{el.value = data && typeof data.fields?.[el.dataset.field]==='string' ? data.fields[el.dataset.field] : '';});
      name.value=data && typeof data.author==='string' ? data.author : '';
      savedFields=data?.fields || {};
      updateCompletion();status(data?'Открыт сохранённый черновик выбранной группы и команды.':'Новый черновик. Записи сохраняются только в этом браузере.');
    }
    team.addEventListener('change',load);window.addEventListener('pmgroupchange',load);
    fields.forEach(el=>el.addEventListener('input',save));name.addEventListener('input',save);
    document.querySelector('[data-save]')?.addEventListener('click',save);
    document.querySelector('[data-download-json]')?.addEventListener('click',()=>{save();download(`project-${group}-team-${team.value}.json`,JSON.stringify(payload(),null,2),'application/json;charset=utf-8');status('Файл данных скачан. Его можно загрузить в эту тетрадь на другом устройстве.');});
    document.querySelector('[data-download-work]')?.addEventListener('click',()=>{
      save();const data=payload();
      const body=fields.map(el=>{const label=form.querySelector(`label[for="${el.id}"]`);return `<section><h2>${escapeHtml(label?.textContent||el.dataset.field)}</h2><p style="white-space:pre-wrap">${escapeHtml(el.value||'Не заполнено')}</p></section>`;}).join('');
      const html=`<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Проектный менеджмент — работа команды</title><style>body{font:16px/1.6 system-ui,Arial,sans-serif;max-width:900px;margin:40px auto;padding:0 20px;color:#172a38}h1{font-size:30px}h2{font-size:19px;border-bottom:1px solid #ccc;padding-bottom:7px}section{margin:28px 0}p{overflow-wrap:anywhere}@media print{body{margin:0}section{break-inside:avoid}}</style><h1>Проектный менеджмент</h1><p>Группа ${escapeHtml(groupLabels[group])}, команда ${escapeHtml(team.value)}<br>Автор / состав команды: ${escapeHtml(name.value||'Не указан')}</p>${body}</html>`;
      download(`project-${group}-team-${team.value}.html`,html,'text/html;charset=utf-8');status('Работа скачана. Откройте файл для просмотра или печати и передайте преподавателю согласованным способом.');
    });
    const importInput=document.querySelector('[data-import]');
    importInput?.addEventListener('change',async()=>{
      const file=importInput.files?.[0];if(!file)return;
      if(file.size>500000){status('Файл слишком большой. Загрузите файл данных тетради размером до 500 КБ.');return;}
      try{
        const data=JSON.parse(await file.text());
        if(data.schema!=='pm-course-2026-v1'||!allowedGroups.includes(data.group)||!/^[1-5]$/.test(String(data.team))||!data.fields||typeof data.fields!=='object')throw new Error('schema');
        if(fields.some(el=>el.value.trim())&&!confirm('Заменить текущий черновик содержимым файла? Перед заменой можно скачать работу.'))return;
        group=data.group;team.value=String(data.team);updateGroupLinks();
        const importUrl=new URL(location.href);importUrl.searchParams.set('group',group);history.replaceState(null,'',importUrl);
        activeKey=key();
        fields.forEach(el=>{el.value=typeof data.fields[el.dataset.field]==='string'?data.fields[el.dataset.field].slice(0,30000):'';});
        name.value=typeof data.author==='string'?data.author.slice(0,300):'';save();status('Файл загружен. Проверьте группу, команду и записи.');
      }catch{status('Не удалось прочитать файл. Используйте JSON, скачанный из этой рабочей тетради.');}
      importInput.value='';
    });
    document.querySelector('[data-clear]')?.addEventListener('click',()=>{
      if(!confirm('Очистить черновик выбранной группы и команды на этом устройстве? Скачанный файл останется у вас.'))return;
      storage.remove(activeKey);fields.forEach(el=>{el.value='';});name.value='';savedFields={};updateCompletion();status('Черновик выбранной группы и команды очищен.');
    });
    load();
  }

  document.querySelectorAll('[data-quiz]').forEach(quiz=>{
    let key='',saved={};
    const loadQuiz=()=>{
      key=`pm-course-2026-v1:quiz:${quiz.dataset.quiz}:${group}`;
      saved={};try{const decoded=JSON.parse(storage.read(key)||'{}');if(decoded&&typeof decoded==='object')saved=decoded;}catch{}
      quiz.querySelectorAll('input[type=radio]').forEach(input=>{input.checked=saved[input.name]===input.value;});
      const state=quiz.querySelector('[data-quiz-status]');if(state)state.textContent='';
    };
    quiz.querySelectorAll('input[type=radio]').forEach(input=>{
      input.addEventListener('change',()=>{saved[input.name]=input.value;storage.write(key,JSON.stringify(saved));});
    });
    loadQuiz();window.addEventListener('pmgroupchange',loadQuiz);
    quiz.querySelector('[data-quiz-export]')?.addEventListener('click',()=>{
      const q=[...quiz.querySelectorAll('.quiz-question')].map((el,i)=>{
        const selected=el.querySelector('input:checked');return `${i+1}. ${el.querySelector('p')?.textContent}\nОтвет: ${selected?.closest('label')?.textContent.trim() || 'Не выбран'}`;
      });
      download(`project-selfcheck-${group}-${quiz.dataset.quiz}.txt`,`Проектный менеджмент. ${groupLabels[group]}\n\n${q.join('\n\n')}`);
      quiz.querySelector('[data-quiz-status]').textContent='Ответы скачаны. Сопоставьте обоснование с лекцией и обсудите на занятии.';
    });
  });

  const deck=document.querySelector('[data-deck]');
  if(deck){
    const slides=[...deck.querySelectorAll('.slide')];let index=0;
    const show=n=>{index=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,i)=>s.hidden=i!==index);setText('[data-slide-count]',`${index+1} / ${slides.length}`);deck.querySelector('[data-slide-prev]').disabled=index===0;deck.querySelector('[data-slide-next]').disabled=index===slides.length-1;};
    deck.querySelector('[data-slide-prev]').addEventListener('click',()=>show(index-1));
    deck.querySelector('[data-slide-next]').addEventListener('click',()=>show(index+1));
    deck.addEventListener('keydown',e=>{if(e.target.matches('input,textarea,select'))return;if(e.key==='ArrowRight'){e.preventDefault();show(index+1);}if(e.key==='ArrowLeft'){e.preventDefault();show(index-1);}});
    show(0);
  }
})();
