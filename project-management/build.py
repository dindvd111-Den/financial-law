from pathlib import Path
from html import escape
from datetime import datetime
import json, re

ROOT=Path(__file__).resolve().parent
OUT=ROOT
SCHEDULE=json.loads((ROOT/'schedule-data.json').read_text())
SOURCE_LIST=json.loads((ROOT/'source-data.json').read_text())
CONTENT=json.loads((ROOT/'course-data.json').read_text()) if (ROOT/'course-data.json').exists() else None
BASE='https://dindvd111-den.github.io/financial-law/project-management/'
GROUPS={'gias':'ГИАС','gp':'ГП','up':'УП','uppik':'УППиК'}
THEMES=[
('Проект, его структура и команда','Как отличить проект от текущей работы, определить результат, разложить работы и распределить роли.'),
('Процессы и функциональные области','Инициация, устав, ценность проекта, календарный план, бюджет, эффективность и риски.'),
('Организационные механизмы','Полномочия, взаимодействие участников, финансирование, стимулы, контроль и управление изменениями.'),
('Коммуникации и заинтересованные стороны','Анализ интересов, план коммуникаций, обратная связь, приёмка и передача результата.')]

def e(x): return escape(str(x),quote=True)
def ps(items):
    if isinstance(items,str):items=[items]
    return ''.join(f'<p>{e(x)}</p>' for x in (items or []))
def ul(items,ordered=False):
    if not items:return ''
    tag='ol' if ordered else 'ul'
    return f'<{tag}>'+''.join(f'<li>{e(x)}</li>' for x in items)+f'</{tag}>'
def table(headers,rows,cls='',label='Таблица учебных данных'):
    return f'<div class="table-wrap" role="region" aria-label="{e(label)}" tabindex="0"><table class="{e(cls)}"><thead><tr>'+''.join(f'<th scope="col">{e(x)}</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def card(title,body,extra=''):
    return f'<section class="card {extra}"><h2>{e(title)}</h2>{body}</section>'
def detail(title,body,opened=False):
    return f'<details {"open" if opened else ""}><summary>{e(title)}</summary><div class="detail-body">{body}</div></details>'
def button(text,href,kind='',group=False):
    return f'<a class="button {kind}" href="{e(href)}" {"data-group-link" if group else ""}>{e(text)}</a>'
def page(title,body,active='home',default_group='gias',standalone=False):
    nav=[('home','index.html','Обзор'),('lecture','lecture.html','Лекция'),('seminar','index.html#routes','Практикумы'),('workbook','workbook.html','Тетрадь'),('sources','sources.html','Источники')]
    links=''.join(f'<a href="{href}" {"aria-current=page" if key==active else ""}>{label}</a>' for key,href,label in nav)
    if standalone:
        style='<style>'+ (OUT/'assets/styles.css').read_text()+'</style>'
        script='<script>document.querySelectorAll("details").forEach(d=>d.open=true);document.querySelectorAll("[data-print]").forEach(b=>b.onclick=()=>window.print());</script>'
        links=f'<a href="{BASE}">Открыть курс в интернете</a>'
        body=re.sub(r'href="((?!https?:|#)[^"]+\.html[^\"]*)"',lambda m:'href="'+BASE+m.group(1)+'"',body)
    else:
        style='<link rel="stylesheet" href="assets/styles.css?v=20261207">'
        script='<script src="assets/app.js?v=20261207" defer></script>'
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>{e(title)} — Проектный менеджмент</title><meta name="description" content="Лекции, установочные семинары и рабочая тетрадь по проектному менеджменту для магистрантов РГУП. Преподаватель Дудник Д. В."><link rel="icon" href="assets/icon.svg" type="image/svg+xml">{style}</head>
<body data-default-group="{default_group}"><a class="skip" href="#main">Перейти к содержанию</a>
<header class="site-header"><div class="header-inner"><a class="brand" href="index.html"><span class="brand-mark" aria-hidden="true">ПМ</span><span>Проектный менеджмент<small>СКФ РГУП имени В. М. Лебедева</small></span></a><nav class="main-nav" aria-label="Разделы курса">{links}</nav></div></header>
<main id="main">{body}</main>
<footer class="site-footer"><div class="container footer-inner"><div>Магистратура 40.04.01 «Юриспруденция»<br>Преподаватель Дудник Д. В. Декабрь 2026.</div><div><a href="materials.html">Материалы для печати</a><br><span class="small">Учебные кейсы содержат вымышленные данные.</span></div></div></footer>{script}</body></html>'''
def write(name,title,body,active='home',default_group='gias',standalone=False):
    (OUT/name).write_text(page(title,body,active,default_group,standalone),encoding='utf-8')
def heading(label,title,intro,actions=''):
    return f'<div class="container page-heading"><p class="breadcrumb"><a href="index.html">Курс</a> / {e(label)}</p><h1>{e(title)}</h1><p>{e(intro)}</p>{actions}</div>'
def schedule_html():
    rows=[]
    for event in SCHEDULE['events']:
        group=event['group'].split()[-1];slug=next(k for k,v in GROUPS.items() if v==group)
        if event['kind']=='Установочная лекция':href='lecture.html?group='+slug;label='Лекция'
        elif group=='ГИАС':href='seminar-gias-'+('1' if event['date'].endswith('10') else '2')+'.html?group=gias';label='Семинар '+('А' if event['date'].endswith('10') else 'Б')
        else:href='seminar.html?group='+slug;label='Семинар'
        date=datetime.fromisoformat(event['date']).strftime('%d.%m')
        rows.append([f'<strong>{date}</strong><br><span class="small muted">{e(event["weekday"])}</span>',f'<span class="nowrap">{e(event["time"])}</span>',e(event['kind']),f'<strong>{e(group)}</strong><br><span class="small muted">1 курс, 3/26, Ю МАГ ЗФО</span>',e(event['room']),f'<a href="{href}">{label}</a>'])
    return table(['Дата','Время','Занятие','Группа','Ауд.','Материал'],rows,'schedule-table','Расписание восьми занятий по проектному менеджменту')

def build_home():
    routes=''
    data=[('gias','10 и 11 декабря','Два последовательных семинара: сначала паспорт, команда и план; затем риски, изменения и защита.','seminar-gias-1.html?group=gias','Начать семинар А'),('gp','21 и 28 декабря','Установочная лекция и комплексный семинар. Вариант проекта для гражданско-правовой специализации.','lecture.html?group=gp','Открыть лекцию'),('up','22 и 23 декабря','Установочная лекция и комплексный семинар. Вариант проекта для уголовно-правовой специализации.','lecture.html?group=up','Открыть лекцию'),('uppik','22 и 23 декабря','Установочная лекция и комплексный семинар. Вариант проекта для программы УППиК.','lecture.html?group=uppik','Открыть лекцию')]
    for slug,dates,desc,href,label in data:
        secondary='seminar-gias-2.html?group=gias' if slug=='gias' else f'seminar.html?group={slug}'
        routes+=f'<article class="card route-card"><div class="card-label">1 курс, 3/26</div><h3>{GROUPS[slug]}</h3><p class="dates">{dates}</p><p>{desc}</p>{button(label,href)}<p class="small"><a href="{secondary}">{"Семинар Б" if slug=="gias" else "Перейти к семинару"}</a></p></article>'
    themes=''.join(f'<article class="card"><div class="card-label">Тема {i+1}</div><h3>{e(t)}</h3><p>{e(d)}</p><a href="lecture.html#module-{i+1}">Читать конспект</a></article>' for i,(t,d) in enumerate(THEMES))
    body=f'''<section class="hero"><div class="container hero-inner"><div><div class="eyebrow">Магистратура. Установочные занятия</div><h1>От замысла<br>к результату проекта</h1><p class="subtitle">Проектный менеджмент для юристов. Разберите принципы, спланируйте проект и защитите решение, которое можно проверить.</p><div class="actions">{button('Выбрать свою группу','#routes')}{button('Читать лекцию','lecture.html','secondary')}</div><div class="hero-meta"><span>10–28 декабря 2026</span><span>Дудник Д. В.</span><span>СКФ РГУП</span></div></div><aside class="hero-map" aria-label="Этапы учебного проекта"><span class="hero-map-title">Что вы подготовите</span><ul class="phase-list"><li><strong>Замысел</strong><span>Цель, результат и границы</span></li><li><strong>План</strong><span>Работы, время и ресурсы</span></li><li><strong>Решение</strong><span>Риски и изменения</span></li><li><strong>Защита</strong><span>Аргументы и критерии приёмки</span></li></ul></aside></div></section>
<div class="container"><section class="section" id="routes"><div class="section-heading"><h2>Ваш маршрут занятий</h2><p>Выберите обозначение магистерской программы. Задания построены на одном учебном проекте с вариантами для разных групп.</p></div><div class="grid four">{routes}</div></section>
<section class="section"><div class="section-heading"><h2>Четыре темы курса</h2><p>Конспекты для установочной лекции и самостоятельной подготовки. Теория сопровождается вопросами, примерами и инструментами.</p></div><div class="grid two">{themes}</div></section>
<section class="section"><div class="grid two"><article class="card"><div class="card-label">Практика</div><h2>Проект юридической клиники</h2><p>Команда запускает учебную систему записи на консультации. У проекта есть срок, лимит ресурсов и измеримые требования. Потребуется согласовать интересы участников и обосновать изменения.</p><p class="muted">Все организации, суммы, сроки и данные в кейсе вымышлены. Для работы используйте синтетические записи.</p>{button('Открыть задания','seminar-gias-1.html','secondary')}</article><article class="card"><div class="card-label">Рабочие материалы</div><h2>Тетрадь команды</h2><p>Паспорт проекта, план работ, бюджет, матрица ответственности, риски, коммуникации и запрос на изменение в одной форме.</p><p class="muted">Черновик хранится на вашем устройстве. Готовую работу можно скачать и передать преподавателю.</p>{button('Заполнить тетрадь','workbook.html')}{' '+button('Версия для печати','materials.html','secondary')}</article></div></section>
<section class="section" id="schedule"><div class="section-heading"><h2>Занятия в декабре</h2><p>Время московское. Записи сверены с персональным расписанием РГУП 7 декабря 2026 года.</p></div>{schedule_html()}<p class="small muted">На 14–20 декабря занятий по этой дисциплине в полученной месячной странице нет. Перед занятием проверьте <a href="{e(SCHEDULE['source_url'])}" target="_blank" rel="noopener">официальное расписание</a>.</p></section>
<section class="section"><div class="card"><h2>Как работать на семинаре</h2><div class="grid three"><div><h3>Сначала самостоятельно</h3><p>Прочитайте условие, отделите факты от допущений и запишите собственный короткий ответ.</p></div><div><h3>Затем в команде</h3><p>Распределите роли, выполните свой участок работы и проверьте решение соседней команды.</p></div><div><h3>В конце — защита</h3><p>Покажите расчёты и доказательства. Сдайте общий результат и индивидуальный вывод.</p></div></div><p class="small muted">Для небольшой группы роли можно совмещать. Если устройство недоступно, выполняйте задания в тетради. Формат передачи работы согласуйте с преподавателем.</p></div></section></div>'''
    write('index.html','Курс для магистрантов',body)

WORKBOOK=[
('Паспорт проекта',[
('problem','Проблема и исходное состояние','Что сейчас не работает? Какими фактами это подтверждается?'),
('goal','Цель и показатели','Какой результат, для кого и к какому сроку требуется? Как его проверить?'),
('scope','Содержание и границы','Что входит в проект; что сознательно остаётся за его пределами?'),
('acceptance','Критерии приёмки','Результат, измеримый критерий, проверяющий, подтверждающий документ.'),
('assumptions','Ограничения и допущения','Отдельно перечислите установленное условием и принятые вами допущения.')]),
('План работ и срок',[
('wbs','Структура результатов и работ','Не менее двух уровней: результат, пакет работ, проверяемый итог.'),
('network','Зависимости и календарный расчёт','Код; предшественники; длительность; раннее начало; раннее окончание; резерв.'),
('critical','Критический путь и контрольные точки','Покажите ход расчёта. Назовите результаты, которые проверяются на контрольных точках.')]),
('Бюджет и ресурсы',[
('budget','Расчёт бюджета','Статья; основание расчёта; количество; стоимость; сумма. Резерв отразите отдельно.'),
('cashflow','Доступность денег и людей','Когда нужны ресурсы? Есть ли кассовый разрыв или конкуренция за исполнителей?')]),
('Команда и ответственность',[
('roles','Роли и полномочия','Кто заказчик, руководитель проекта, исполнители, принимающий результат?'),
('raci','Матрица ответственности','Для каждой работы укажите R — исполнителя, A — отвечающего за результат, C — консультируемых, I — информируемых.')]),
('Риски',[
('risks','Реестр рисков','Причина; возможное событие; последствие; вероятность; влияние; владелец; мера; триггер.'),
('response','План реагирования','Что делаем заранее, что после наступления события? Сколько стоит мера и кто её запускает?')]),
('Заинтересованные стороны и коммуникации',[
('stakeholders','Карта участников','Сторона; интерес; влияние; позиция; способ вовлечения.'),
('communications','План коммуникаций','Кому; что сообщаем; для какого решения; формат; периодичность; ответственный; подтверждение получения.')]),
('Запрос на изменение и решение',[
('change','Запрос на изменение','Кто и что предлагает изменить, почему и какой результат ожидает?'),
('impact','Оценка последствий','Срок, бюджет, содержание, качество и риски. Укажите необходимые повторные проверки.'),
('decision','Решение и полномочия','Принять, отклонить или отложить? Кто вправе решить? Как фиксируются новая версия плана и уведомление команды?')]),
('Защита и индивидуальный вывод',[
('defense','Тезисы защиты проекта','Проблема; решение; проверка срока и бюджета; риски; запрос к заказчику.'),
('peer','Результат взаимной проверки','Один сильный аргумент, одна неточность, один вопрос и внесённое исправление.'),
('reflection','Индивидуальный вывод','Какое ваше решение было наиболее важным? Какие допущения ещё требуют проверки?')])]

def build_workbook():
    sections=''
    for i,(title,fields) in enumerate(WORKBOOK):
        inputs=''.join(f'<div class="field"><label for="wb-{key}">{e(label)}</label><textarea id="wb-{key}" data-field="{key}" rows="4" maxlength="30000" placeholder="{e(helptext)}"></textarea><p class="help">{e(helptext)}</p></div>' for key,label,helptext in fields)
        sections+=f'<details {"open" if i==0 else ""}><summary>{e(title)} <span class="completion" data-section-completion>0/{len(fields)}</span></summary><div class="detail-body">{inputs}</div></details>'
    body=heading('Рабочая тетрадь','Проект на одной рабочей площадке','Заполните нужные разделы по заданию семинара. Черновики разделяются по группе и номеру команды. Это учебная форма; данные не отправляются преподавателю автоматически.')
    body+=f'''<div class="container layout"><aside class="side-nav no-print"><span class="label">Работа команды</span><a href="#setup">Выбрать группу</a><a href="#workbook">Заполнить разделы</a><a href="#export">Скачать работу</a><a href="seminar-gias-1.html">Задания ГИАС</a><a href="seminar.html?group=gp">Общий семинар</a></aside><div class="content-stack"><section class="card" id="setup"><h2>Группа и команда</h2><div class="field-row"><div class="field"><label for="wb-group">Магистерская программа</label><select id="wb-group" data-group-select>{''.join(f'<option value="{k}">{v}</option>' for k,v in GROUPS.items())}</select></div><div class="field"><label for="wb-team">Номер команды</label><select id="wb-team" data-team>{''.join(f'<option value="{i}">Команда {i}</option>' for i in range(1,6))}</select></div></div><div class="field"><label for="wb-author">Автор или состав команды (по желанию)</label><input id="wb-author" data-author type="text" maxlength="300" autocomplete="off" placeholder="Можно указать инициалы или учебный псевдоним"></div><p class="small muted">Черновики видны другим пользователям этого браузера. Не вводите реальные сведения о клиентах, делах и обращениях. Перед работой на общем устройстве скачайте предыдущий черновик или выберите другую команду.</p><p class="save-status" data-save-status role="status" aria-live="polite"></p><p class="small" data-completion></p></section><form class="workbook-form" data-workbook id="workbook" onsubmit="return false">{sections}</form><section class="card no-print" id="export"><h2>Сохранить результат</h2><p>Файл работы можно открыть в браузере и распечатать или сохранить в PDF. Файл данных позволяет продолжить заполнение на другом устройстве.</p><div class="actions"><button class="button" type="button" data-download-work>Скачать работу</button><button class="button secondary" type="button" data-download-json>Скачать данные JSON</button><button class="button secondary" type="button" data-print>Печать / PDF</button></div><div class="field" style="margin-top:22px"><label for="wb-import">Продолжить работу из файла данных</label><input id="wb-import" type="file" accept=".json,application/json" data-import><p class="help">Файл JSON из этой тетради, не более 500 КБ.</p></div><div class="actions"><button class="button quiet" type="button" data-save>Сохранить черновик</button><button class="button quiet" type="button" data-clear>Очистить эту команду</button></div><p class="save-status" data-save-status role="status"></p></section></div></div>'''
    write('workbook.html','Рабочая тетрадь',body,'workbook')

def sources_html():
    sources=[
      ('PMI: введение в управление проектами','https://www.pmi.org/about/what-is-project-management','Базовые понятия, результаты, содержание и выбор подхода. Используется открытая справочная страница.'),
      ('Европейская комиссия: методология PM²','https://pm2.europa.eu/pm2-methodologies/pm2-project-management_en','Жизненный цикл, роли, управленческие решения и контроль переходов между фазами.'),
      ('Европейская комиссия: документы PM²','https://pm2.europa.eu/pm2-artefacts_en','Состав документов проекта: устав, планы, журналы рисков и изменений, приёмка. Формы в нашей тетради — авторские учебные адаптации.'),
      ('PMI: структура декомпозиции работ','https://www.pmi.org/standards/work-breakdown-structures-third-edition','Открытое описание стандарта Work Breakdown Structures. Полный текст стандарта может требовать отдельного доступа.'),
      ('Scrum Guide 2020, официальный русский перевод','https://scrumguides.org/docs/scrumguide/v2020/2020-Scrum-Guide-Russian.pdf','Для дополнительного сравнения подходов. Перевод размещён на сайте Scrum Guides. Scrum не заменяет общую систему управления любым проектом.'),
      ('Официальное персональное расписание РГУП',SCHEDULE['source_url'],'Даты, виды занятий, группы и аудитории. Полученная месячная страница проверена 7 декабря 2026 года.')]
    return '<div class="source-list">'+''.join(f'<article class="card"><h3><a href="{e(url)}" target="_blank" rel="noopener">{e(title)}</a></h3><p>{e(desc)}</p></article>' for title,url,desc in sources)+'</div>'
def build_sources():
    body=heading('Источники','Программа и опорные материалы','Лекционные объяснения, задачи, числовые данные и рабочие формы подготовлены для учебной практики. Первоисточники ниже позволяют проверить используемые понятия и методы.')
    body+=f'<div class="container"><section class="section"><div class="card"><h2>Основа структуры курса</h2><p>Четыре темы соответствуют разделам 4.1 и 4.2 ранее подготовленной рабочей версии программы «Проектный менеджмент» для магистратуры 40.04.01 «Юриспруденция», набор 2026 года. Материалы развивают управление проектом, командную работу и самооценку.</p><p>Этот сайт содержит учебные материалы преподавателя. Он не устанавливает новую учебную нагрузку или официальные пороги зачёта. Баллы в практикумах служат для учебной обратной связи.</p><p>Подготовка к зачёту: объяснять понятия, показывать расчёт и обосновывать решение ситуации. В подготовленном комплекте билетов предусмотрены два теоретических вопроса и практическая задача.</p></div></section><section class="section"><h2>Открытые первоисточники</h2>{sources_html()}</section><section class="section"><div class="card"><h2>Работа с учебными данными</h2><p>Ситуации, ограничения, вероятности, денежные суммы и сроки в практикумах заданы для обучения. Они не описывают реальные дела и не служат правовым заключением. Ответ необходимо строить на фактах условия; дополнительные допущения обозначаются явно.</p><p>Рабочая тетрадь хранит черновики только в браузере. Чтобы передать результат преподавателю, скачайте работу и используйте согласованный с ним способ.</p></div></section></div>'
    write('sources.html','Источники и методическая основа',body,'sources')

def timeline_html(items):
    out='<ol class="timeline">';position=0
    for item in items:
        end=position+item['minutes']
        out+=f'<li><strong>{position}–{end} мин</strong><p>{e(item["task"])}</p></li>';position=end
    return out+'</ol>'

def lecture_modules_html():
    fragments=[]
    source_map={s['id']:s for s in CONTENT['sources']}
    for i,m in enumerate(CONTENT['modules'],1):
        intro=f'<div class="module-heading"><div class="eyebrow">Тема {i}</div><h2>{e(m["title"])}</h2><p>{e(m["goal"])}</p></div>'
        text=detail('После изучения темы вы сможете',ul(m['outcomes']))
        for section in m['lecture']:
            text+=f'<h3>{e(section["title"])}</h3>'+ps(section.get('paragraphs',[]))
            if section.get('bullets'):text+=ul(section['bullets'])
            if section.get('table'):
                t=section['table'];text+=table(t['headers'],[[e(x) for x in r] for r in t['rows']])
        text+=detail('Вопросы для самопроверки',ul(m['reflection'],True))
        refs='; '.join(f'<a href="{e(source_map[s]["url"])}" target="_blank" rel="noopener">{e(source_map[s]["title"])}</a>' for s in m['source_ids'] if s in source_map)
        text+=f'<p class="source-note">Опорные материалы: {refs}. Примеры и пояснения адаптированы для учебного курса.</p>'
        fragments.append(f'<article class="card prose" id="module-{i}">{intro}{text}</article>')
    return ''.join(fragments)

SLIDES=[
('Проект начинается с потребности',['Какое изменение требуется организации или пользователю?','Какой результат покажет, что задача решена?','Какие срок, ресурс и ограничения уже заданы?']),
('Три разных уровня результата',['Продукт: созданный документ, сервис или прототип.','Непосредственный результат: что теперь можно делать иначе.','Полезный эффект: ценность, которую предстоит измерить.']),
('Устав задаёт общие обязательства',['Цель, содержание и исключения.','Заказчик, руководитель и границы полномочий.','Критерии приёмки, допущения и ограничения.']),
('От содержания к календарю',['WBS: результаты и пакеты работ.','Зависимости и длительности: что можно делать параллельно.','Критический путь и резервы: где срок действительно уязвим.']),
('Бюджет и денежный поток',['Оцените стоимость каждого пакета, сохранив основания расчёта.','Отдельно покажите базовые затраты, резерв и общий лимит.','Проверьте, доступны ли деньги и исполнители в нужный момент.']),
('Управляйте неопределённостью',['Причина → возможное событие → последствие.','Для каждого существенного риска: владелец, мера и триггер.','Ожидаемая потеря — расчётная величина, а не гарантированный расход.']),
('Роли должны приводить к решениям',['R выполняет, A отвечает за итог, C консультирует, I информируется.','Согласуйте ресурсные приоритеты проектной и текущей работы.','Определите, куда передавать вопрос за пределами полномочий.']),
('Изменение требует оценки',['Сначала зафиксируйте предложение и основание.','Оцените влияние на содержание, срок, стоимость, качество и риск.','После решения обновите план, версию и сообщения участникам.']),
('Коммуникация ведёт к действию',['Кому нужна информация и для какого решения?','Какие факты, варианты и последствия следует сообщить?','Когда нужен ответ и как подтвердить понимание?']),
('Завершение — это передача результата',['Сопоставьте факты испытания с критериями приёмки.','Назначьте владельца дальнейшей эксплуатации.','Зафиксируйте остаточные вопросы и способ оценки эффекта.']),
('Как защищать проектное решение',['Факт → инструмент анализа → расчёт или аргумент.','Решение → ответственный → следующий шаг.','Отдельно назовите допущения, способные изменить ваш вывод.']),
('Подготовка к практикуму',['Прочитайте условие и исходные числовые данные.','Сформулируйте цель и два критерия приёмки самостоятельно.','На семинаре согласуйте решение в команде и проверьте его по рубрике.'])]

def deck_html():
    slides=''.join(f'<section class="slide" {"hidden" if i else ""}><div class="eyebrow">Установочная лекция</div><h2>{e(t)}</h2>{ul(b)}</section>' for i,(t,b) in enumerate(SLIDES))
    return f'<section class="lecture-presentation no-print" data-deck aria-label="Опорные слайды лекции" tabindex="0"><h2>Опорные слайды</h2><p class="muted">12 экранов для объяснения и обсуждения. Полный конспект расположен ниже. Можно переключать стрелками клавиатуры, когда фокус находится здесь.</p>{slides}<div class="actions"><button class="button secondary" data-slide-prev type="button">Предыдущий</button><span class="slide-count" data-slide-count aria-live="polite"></span><button class="button" data-slide-next type="button">Следующий</button></div></section>'

def quiz_html():
    questions=''
    for q in CONTENT['quiz']:
        options=''.join(f'<label class="quiz-option"><input type="radio" name="{q["id"]}" value="{j}"><span>{e(t)}</span></label>' for j,t in enumerate(q['options']))
        questions+=f'<div class="quiz-question"><p>{e(q["question"])}</p>{options}</div>'
    return f'<section class="card" id="selfcheck" data-quiz="diagnostic"><h2>Проверка понимания</h2><p>Выберите ответы и подготовьте объяснение. Это диагностическое задание для обсуждения: сайт сохраняет выбранные варианты, но не выставляет оценку.</p><div class="toolbar no-print"><label for="quiz-group">Группа</label><select id="quiz-group" data-group-select>{"".join(f"<option value=\"{k}\">{v}</option>" for k,v in GROUPS.items())}</select></div>{questions}<div class="actions no-print"><button class="button secondary" type="button" data-quiz-export>Скачать свои ответы</button></div><p class="save-status" data-quiz-status role="status"></p></section>'

def build_lecture():
    ls=CONTENT['lecture_session']
    top=heading('Лекционный конспект','Проектный менеджмент: четыре темы',ls['purpose'],'<div class="actions no-print">'+button('Перейти к практикуму','seminar.html','',True)+'<button class="button secondary" type="button" data-print>Печать конспекта / PDF</button></div>')
    sidenav='<aside class="side-nav"><span class="label">Содержание лекции</span><a href="#lecture-plan">Маршрут на 80 минут</a>'+''.join(f'<a href="#module-{i}">{i}. {e(title)}</a>' for i,(title,_) in enumerate(THEMES,1))+'<a href="#selfcheck">Проверка понимания</a><a href="workbook.html" data-group-link>Рабочая тетрадь</a></aside>'
    plan=card('Маршрут установочной лекции',timeline_html(ls['timeline'])+detail('Вопросы к аудитории',ul(ls['questions_for_audience'],True))+detail('До семинара',ul(ls['before_seminar'],True)))
    body=top+f'<div class="container layout">{sidenav}<div class="content-stack"><div id="lecture-plan">{plan}</div>{deck_html()}{lecture_modules_html()}{quiz_html()}</div></div>'
    write('lecture.html','Лекция и конспекты',body,'lecture','gp')

def case_html(include_risks=True):
    c=CONTENT['case']
    text=ps([c['brief'],c['purpose']])+ul(c['baseline'])
    text+=detail('Кто участвует в проекте',table(['Роль','Участник','Полномочия'],[[e(r['role']),e(r['person']),e(r['authority'])] for r in c['roles']]))
    wt=c['work_table'];text+='<h3>Исходные работы A–H</h3>'+table(wt['headers'],[[e(x) for x in row] for row in wt['rows']],label='Исходные работы, зависимости, длительности и затраты')
    text+='<h3>Правила расчёта</h3>'+ul(c['calculation_rules'])
    if include_risks:
        rt=c['risk_table'];text+='<h3>Данные для оценки рисков</h3>'+table(rt['headers'],[[e(x).replace('.',',') if isinstance(x,float) else e(x) for x in row] for row in rt['rows']],label='Данные вероятностей и стоимости мер по рискам')
    return text

def variants_html(interactive=True):
    cards=''
    for v in CONTENT['variants']:
        attrs=f'data-variant="{v["id"]}" {"hidden" if v["id"]!="gp" else ""}' if interactive else ''
        cards+=f'<section class="note" {attrs}><div class="card-label">Вариант {e(v["label"])}</div><h3>{e(v["title"])}</h3><p>{e(v["context"])}</p><p><strong>Карточка изменения:</strong> {e(v["change"])}</p><p class="small">В расчёте изменения меняются только параметры C; остальные зависимости и объём проверок сохраняются. Меры из таблицы рисков считайте отдельным упражнением, если не объединяете их явно с изменением.</p></section>'
    return cards

def timer_html():
    return '<div class="timer no-print" data-timer><label for="stage-minutes">Минут на этап</label><input id="stage-minutes" type="number" min="1" max="80" value="10"><output aria-label="Осталось времени">10:00</output><button type="button" data-start>Старт</button><button type="button" data-reset>Сброс</button><span class="small" data-timer-status role="status"></span></div>'

def seminar_content(sem,interactive=True):
    sid=sem['id'];o=CONTENT['organization'];integrated=sid=='integrated'
    groupbar=''
    if integrated:
        groupbar=('<div class="toolbar no-print"><label for="seminar-group">Магистерская программа</label><select id="seminar-group" data-group-select>'+''.join(f'<option value="{k}">{v}</option>' for k,v in GROUPS.items() if k!='gias')+'</select></div>') if interactive else ''
        groupbar+=variants_html(interactive)
    p=f'<section class="card" id="{sid}-plan"><h2>План на 80 минут</h2>{timeline_html(sem["timeline"])}{timer_html() if interactive else ""}</section>'
    organization=f'<p>Сформируйте до пяти команд. В каждой распределите роли: {e(", ".join(o["roles"]))}.</p><p>{e(o["role_note"])}</p><p><strong>Формула ответа:</strong> {e(o["response_formula"])}</p><p>{e(o["offline_note"])}</p>'
    p+=detail('Организация работы и формат ответа',organization)
    p+=f'<section class="card" id="{sid}-case"><h2>Исходный учебный кейс</h2>{groupbar}{case_html(sid!="gias-a")}</section>'
    p+=f'<section class="card"><h2>Разминка</h2><p>Сначала ответьте самостоятельно, затем сопоставьте позиции в команде.</p>{ul(sem["warmup"],True)}</section>'
    if sem.get('change_card'):
        cc=sem['change_card'];p+=f'<section class="note"><h2>{e(cc["title"])}</h2><p>{e(cc["text"])}</p><p class="small">Расчёт изменения и расчёт мер риска — самостоятельные упражнения. Если объединяете решения, добавьте фактическую цену мер к изменённому бюджету отдельно.</p></section>'
    p+=f'<section class="card" id="{sid}-teams"><h2>Задания команд</h2><p>Откройте задание своей команды. Время подготовки и защиты указано в плане занятия.</p>'
    for team in sem['team_tasks']:
        p+=detail(f'Команда {team["team"]}. {team["title"]}',ps(team['scenario'])+ul(team['tasks'],True))
    if interactive:p+='<div class="actions">'+button('Записать решение в тетрадь','workbook.html','',True)+'</div>'
    p+='</section>'
    p+=f'<section class="card" id="{sid}-common"><h2>Общий практикум</h2>{ps(sem["common_case"]["scenario"])}{ul(sem["common_case"]["tasks"],True)}</section>'
    p+=f'<section class="card"><h2>Взаимная проверка</h2><p>Команда 1 проверяет 2, 2 проверяет 3, 3 проверяет 4, 4 проверяет 5, 5 проверяет 1. В меньшей группе замкните круг по числу команд.</p>{ul(o["peer_review"])}<p>Назовите сильный аргумент, одну неточность и один вопрос. После обсуждения внесите исправление.</p></section>'
    p+=f'<section class="card" id="{sid}-individual"><h2>Индивидуальный результат</h2>{ul(sem["individual"],True)}<h3>Что сдать</h3>{ul(sem["deliverables"])}<p class="small muted">Достаточно записи в тетради или скачанной работы. Электронный способ передачи определяет преподаватель.</p></section>'
    rubric=table(['Критерий','Максимум баллов'],[[e(r['criterion']),e(r['points'])] for r in sem['rubric']])
    p+=f'<section class="card"><h2>Учебная рубрика</h2>{rubric}<p class="small muted">Всего 10 баллов для обратной связи на этом практикуме. Это не официальная шкала итогового зачёта. Учитываются обоснование, ход расчёта и индивидуальное участие.</p></section>'
    p+=f'<section class="card"><h2>Самостоятельная работа</h2>{ul(sem["homework"],True)}</section>'
    return p

def build_seminars():
    mapping={'gias-a':('seminar-gias-1.html','ГИАС: семинар А','10 декабря, 18:30–19:50, аудитория 605.','gias'),'gias-b':('seminar-gias-2.html','ГИАС: семинар Б','11 декабря, 17:00–18:20, аудитория 611.','gias'),'integrated':('seminar.html','Комплексный установочный семинар','ГП — 28 декабря; УП и УППиК — 23 декабря. Выберите свою программу в блоке исходных данных.','gp')}
    for sem in CONTENT['seminars']:
        fn,title,intro,group=mapping[sem['id']];sid=sem['id']
        nav=f'<aside class="side-nav"><span class="label">Практикум</span><a href="#{sid}-plan">План занятия</a><a href="#{sid}-case">Условие и данные</a><a href="#{sid}-teams">Задания команд</a><a href="#{sid}-common">Общий практикум</a><a href="#{sid}-individual">Что сдать</a><a href="workbook.html" data-group-link>Рабочая тетрадь</a><hr class="subtle-rule"><a href="seminar-gias-1.html?group=gias">ГИАС: семинар А</a><a href="seminar-gias-2.html?group=gias">ГИАС: семинар Б</a><a href="seminar.html?group=gp">ГП / УП / УППиК</a></aside>'
        top=heading('Установочный семинар',title,intro+' '+sem['goal'],'<div class="actions no-print">'+button('Рабочая тетрадь','workbook.html','',True)+'<button class="button secondary" type="button" data-print>Печать задания / PDF</button>'+button('Лекционный конспект','lecture.html','secondary',True)+'</div>')
        body=top+f'<div class="container layout">{nav}<div class="content-stack">{seminar_content(sem)}</div></div>'
        write(fn,title,body,'seminar',group)

def build_print_materials():
    top=heading('Материалы для печати','Проектный менеджмент: учебный комплект','Конспекты четырёх тем, три сценария семинаров, профильные варианты и бланки. СКФ РГУП имени В. М. Лебедева, магистратура 40.04.01. Декабрь 2026.','<div class="actions no-print"><button class="button" type="button" data-print>Печать / сохранить PDF</button><a class="button secondary" href="materials.html" download="project-management-materials.html">Скачать HTML-комплект</a></div>')
    body=top+'<div class="container"><section class="section"><h2>Расписание и маршруты</h2>'+schedule_html()+'</section><section class="section"><h2>Лекционные материалы</h2>'+lecture_modules_html()+'</section>'
    for sem in CONTENT['seminars']:
        body+=f'<section class="section"><h2>{e(sem["title"])}</h2><p>{e(sem["goal"])}</p>{seminar_content(sem,False)}</section>'
    body+='<section class="section"><h2>Бланки для работы на бумаге</h2>'
    for title,fields in WORKBOOK:
        body+=f'<div class="card"><h3>{e(title)}</h3>'+''.join(f'<h4>{e(label)}</h4><p class="small muted">{e(hint)}</p><p>___________________________________________________________________</p><p>___________________________________________________________________</p>' for _,label,hint in fields)+'</div>'
    body+='</section><section class="section"><h2>Источники</h2>'+sources_html()+'</section></div>'
    write('materials.html','Полный учебный комплект',body,standalone=True)

if __name__=='__main__':
    build_home();build_workbook();build_sources()
    if CONTENT:
        build_lecture();build_seminars();build_print_materials()
    print('Built:', ', '.join(p.name for p in OUT.glob('*.html')))
