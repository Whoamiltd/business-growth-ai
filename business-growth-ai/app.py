import os, json, sqlite3
from pathlib import Path
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from calculations import analyze_business, money
from ai_analyzer import get_ai_analysis

load_dotenv()
DB = Path(__file__).with_name("business_growth.db")
MUSIC_DIR = Path(__file__).parent / "assets" / "music"
st.set_page_config(page_title="Business Growth AI", page_icon="📈", layout="wide")
st.markdown("""<style>
.stApp{background:#fbfaf7;color:#243746}.block-container{max-width:1180px;padding:2rem 1.5rem 4rem}
[data-testid=stMetric]{background:#fff;border:1px solid #e8ece8;padding:18px;border-radius:16px;box-shadow:0 4px 16px #28484b0b}
button[kind=primary]{background:#397e7b;border-color:#397e7b} h1,h2,h3{letter-spacing:-.03em}
[data-testid=stSidebar]{background:#f2f5f2} .stProgress>div>div{background:#548d87}
div[data-testid=stVerticalBlockBorderWrapper]{border-radius:16px} .block-container{animation:appear .35s ease-out}
@keyframes appear{from{opacity:.6;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}
@media(max-width:700px){.block-container{padding:.8rem .7rem 2rem}h1{font-size:1.8rem}}
</style>""", unsafe_allow_html=True)

def db(save=None, reset=False):
    with sqlite3.connect(DB) as con:
        con.execute("CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY CHECK(id=1), payload TEXT)")
        if reset: con.execute("DELETE FROM profile")
        if save is not None: con.execute("INSERT OR REPLACE INTO profile VALUES (1, ?)", (json.dumps(save, ensure_ascii=False),))
        row=con.execute("SELECT payload FROM profile WHERE id=1").fetchone()
    return json.loads(row[0]) if row else None

DEMO={"Салон красоты":{"business_type":"Салон красоты","clients_per_month":180,"average_check":3200,"margin_percent":58,"fixed_costs":210000,"return_rate_percent":32},"Кофейня":{"business_type":"Кофейня","clients_per_month":1200,"average_check":550,"margin_percent":64,"fixed_costs":390000,"return_rate_percent":42},"Интернет-магазин":{"business_type":"Интернет-магазин","clients_per_month":420,"average_check":4100,"margin_percent":38,"fixed_costs":280000,"return_rate_percent":24}}
if "profile" not in st.session_state: st.session_state.profile=db() or {"business_name":"Мой бизнес","business_type":"Другое","clients_per_month":0,"average_check":0,"margin_percent":40,"fixed_costs":0,"return_rate_percent":0,"goals":{"return_rate_percent":40,"margin_percent":50,"average_check":3000,"revenue":500000,"estimated_profit":100000}}
p=st.session_state.profile
st.title("📈 Business Growth AI")
st.caption("Понятная диагностика, цели и проверяемые действия для вашего бизнеса")
with st.sidebar:
    st.header("Профиль бизнеса")
    p["business_name"]=st.text_input("Название",p.get("business_name","Мой бизнес"))
    p["business_type"]=st.selectbox("Тип бизнеса",["Другое",*DEMO.keys(),"Фитнес / студия","Розничный магазин"],index=["Другое",*DEMO.keys(),"Фитнес / студия","Розничный магазин"].index(p.get("business_type","Другое")) if p.get("business_type") in ["Другое",*DEMO.keys(),"Фитнес / студия","Розничный магазин"] else 0)
    p["clients_per_month"]=st.number_input("Клиентов / заказов в месяц",0,10000000,int(p.get("clients_per_month",0)))
    p["average_check"]=st.number_input("Средний чек, ₽",0.0,100000000.0,float(p.get("average_check",0)))
    p["margin_percent"]=st.slider("Маржинальность, %",0,100,int(p.get("margin_percent",40)))
    p["fixed_costs"]=st.number_input("Постоянные расходы, ₽",0.0,1000000000.0,float(p.get("fixed_costs",0)))
    p["return_rate_percent"]=st.slider("Повторные клиенты, %",0,100,int(p.get("return_rate_percent",0)))
    if st.button("Сохранить профиль"): db(p); st.success("Сохранено локально")
    if st.button("Очистить сохранённые данные"): db(reset=True); st.session_state.pop("profile",None); st.rerun()
    demo_name=st.selectbox("Пример для демо",list(DEMO),key="demo_name")
    if st.button("Попробовать демо"):
        name=demo_name
        p.update(DEMO[name]); p["business_name"]="Демо: "+name; st.session_state.profile=p; st.rerun()
p.setdefault("goals",{})
res=analyze_business(p)
pages=["Главная","Мои цели","Сценарии роста","AI-консультант","План роста","Партнёрства","Маркетинг","Перезагрузка"]
page=st.sidebar.radio("Навигация",pages)
if p["business_name"].startswith("Демо:"): st.info("Демонстрационные вымышленные данные. Очистите их или измените профиль.")
if page in ("Главная","Мои цели"):
    st.subheader(p["business_name"])
    cols=st.columns(4)
    for c,label,key in zip(cols,["Выручка","Прямые затраты","Валовая прибыль","Прибыль до налогов*"],["revenue","direct_costs","gross_profit","estimated_profit"]): c.metric(label,money(res[key]))
    st.caption("* Расчётная прибыль не учитывает налоги и неуказанные расходы.")
    st.write(f"Маржинальность {res['margin_percent']}% · постоянные расходы {money(res['fixed_costs'])} · повторные клиенты {res['return_rate_percent']}% · средний чек {money(res['average_check'])}")
    st.bar_chart(pd.DataFrame({"Факт": [res['revenue'],res['gross_profit'],res['estimated_profit']]},index=["Выручка","Валовая прибыль","Расчётная прибыль"]))
    if page=="Мои цели":
        labels={"return_rate_percent":"Повторные клиенты, %","margin_percent":"Маржинальность, %","average_check":"Средний чек, ₽","revenue":"Месячная выручка, ₽","estimated_profit":"Месячная расчётная прибыль, ₽"}
        st.subheader("Мои цели")
        for k,label in labels.items(): p["goals"][k]=st.number_input(label,0.0,1e12,float(p["goals"].get(k,0)),key="goal_"+k)
        res=analyze_business(p)
        for k,label in labels.items():
            g=res["goals"][k]; unit=" п.п." if k in ("return_rate_percent","margin_percent") else ("%" if k.endswith("percent") else " ₽")
            gap=max(0,g["gap"]); progress=min(1,g["current"]/g["target"]) if g["target"]>0 else 1
            with st.container(border=True):
                st.markdown(f"#### {label.replace(', %','').replace(', ₽','')}")
                st.markdown(f"**{g['current']:,.1f}{'%' if unit==' п.п.' else ''} / {g['target']:,.1f}{'%' if unit==' п.п.' else ' ₽'}**")
                st.progress(progress)
                st.caption("Цель достигнута — поддерживайте результат." if g['achieved'] else f"До цели осталось {gap:,.1f}{unit}. Сфокусируйтесь на одном небольшом эксперименте.")
        if st.button("Сохранить цели",type="primary"):
            db(p); st.success("Цели сохранены вместе с профилем.")
elif page=="Сценарии роста":
    st.subheader("Сценарии роста")
    st.caption("Каждый вариант — отдельная гипотеза. Эффекты не складываются автоматически.")
    cases=[("clients_10","Если клиентов станет больше на 10%","Объём продаж растёт на 10%, чек и маржинальность неизменны."),("check_10","Если средний чек вырастет на 10%","Число клиентов и маржинальность сохраняются."),("repeat_pp10","Если доля повторных клиентов вырастет на 10 п.п.","Общее число покупок не меняется: без частоты повторных покупок нельзя достоверно оценить дополнительную выручку."),("margin_5pp","Если маржинальность вырастет на 5 п.п.","Выручка и постоянные расходы неизменны; снижение прямых затрат увеличивает маржу.")]
    for k,title,assume in cases:
        s=res["scenarios"][k]; dr=s["revenue"]-res["revenue"]; dp=s["estimated_profit"]-res["estimated_profit"]
        with st.container(border=True):
            st.markdown(f"#### {title}"); st.caption(assume)
            if k == "repeat_pp10":
                st.info("Статус: недостаточно данных для расчёта финансового эффекта.")
                st.write("Увеличение доли повторных клиентов само по себе не означает больше покупок: без сведений о частоте возвращения нельзя определить, изменится ли общее число заказов.")
                st.markdown("**Чтобы рассчитать эффект, понадобятся:** количество повторных покупок, частота возвращения клиентов и средний чек повторной покупки.")
                continue
            st.write(f"Выручка: **{money(res['revenue'])} → {money(s['revenue'])}**")
            st.write(f"Расчётная прибыль: **{money(res['estimated_profit'])} → {money(s['estimated_profit'])}**")
            st.caption(f"Изменение выручки {money(dr) if dr<0 else '+'+money(dr)} · изменение прибыли {money(dp) if dp<0 else '+'+money(dp)}")
elif page=="AI-консультант":
    if st.button("Проанализировать / повторить",type="primary"):
        key=os.getenv("OPENROUTER_API_KEY",""); model=os.getenv("OPENROUTER_MODEL","openai/gpt-4o-mini")
        if not key: st.warning("OpenRouter не настроен. Добавьте ключ в .env.")
        else:
            try: st.session_state.ai=get_ai_analysis(key,model,p,res)
            except RuntimeError as e: st.error(str(e))
    st.markdown(st.session_state.get("ai","Добавьте показатели и запустите анализ. AI недоступен без OpenRouter."))
elif page=="План роста":
    st.subheader("Ваш план на 30 дней")
    industry=p['business_type']; low_margin=res['margin_percent']<p['goals'].get('margin_percent',50); low_repeat=res['return_rate_percent']<p['goals'].get('return_rate_percent',40)
    playbook={"Салон красоты":["Сформировать список клиентов без визита 45 дней и отправить персональное приглашение на актуальную услугу.","Предложить клиентам при записи подходящую дополнительную услугу и фиксировать согласия.","Сравнить повторные записи по мастерам и услугам; связаться с группой без следующей записи.","Оценить записи, средний чек и маржу; выбрать удачный формат на следующий месяц."],"Кофейня":["В течение недели тестировать пару «кофе + десерт» и ежедневно фиксировать средний чек и себестоимость.","Предложить гостям карту повторных посещений с наградой, не требующей убыточной скидки.","Сравнить продажи пары с предыдущей неделей и скорректировать состав или цену.","Оставить механику с положительной валовой прибылью и зафиксировать новые цели."],"Интернет-магазин":["Подготовить сегмент покупателей товаров с циклом повторной покупки 30–60 дней и отправить релевантное напоминание.","Предложить комплект совместимых товаров; проверить маржу комплекта до запуска.","Сравнить конверсию повторной покупки и средний чек с предыдущим периодом.","Повторить успешное предложение на подходящем сегменте и установить следующую цель."]}
    tasks=playbook.get(industry,["Записать базовые значения выручки, чека, маржи и повторных клиентов.","Провести небольшой тест предложения для текущих клиентов и учитывать затраты.","Сравнить результат теста с исходными показателями и уточнить механику.","Подвести итоги месяца и задать следующий измеримый ориентир."])
    why=["Это помогает проверить разрыв по цели повторных продаж." if low_repeat else "Это проверит рост среднего чека без широкой скидки.","Это связывает рост продаж с целевой маржинальностью." if low_margin else "Это помогает измерить влияние предложения на чек.","Сравнение с исходным периодом отделяет наблюдение от предположений.","Итоги дают основу для следующего цикла решений."]
    done=p.setdefault("plan_done",{})
    if st.button("Пересоздать план"): p["plan_done"]={}; db(p); st.rerun()
    weeks=["Неделя 1 · диагностика и первый тест","Неделя 2 · внедрение","Неделя 3 · оценка и корректировка","Неделя 4 · итоги и новые цели"]
    for i,(week,task,reason) in enumerate(zip(weeks,tasks,why)):
        with st.container(border=True):
            st.markdown(f"#### {week}"); st.write(task); st.caption(f"Почему важно: {reason} · Показатель: {'повторные клиенты' if low_repeat else 'средний чек'} / маржинальность")
            done[str(i)]=st.checkbox("Выполнено",done.get(str(i),False),key=f"task_{i}")
    st.progress(sum(bool(x) for x in done.values())/4); db(p)
elif page=="Партнёрства":
    st.subheader("Идеи партнёрств — категории, не реальные компании")
    ideas={"Салон красоты":["Фитнес-клуб","Фотограф","Свадебный салон"],"Кофейня":["Книжный магазин","Коворкинг","Локальные мероприятия"],"Интернет-магазин":["Блогеры","Смежные магазины","Тематические сообщества"]}
    for cat in ideas.get(p['business_type'],["Локальные компании","Смежные услуги","Профильные сообщества"]):
        st.markdown(f"**{cat}** · польза: обмен аудиторией · акция: совместный бонус без глубокой скидки · риск: разный профиль клиентов")
    st.text_area("Черновик первого сообщения",f"Здравствуйте! Я представляю бизнес «{p['business_name']}». Предлагаю обсудить небольшую совместную акцию для нашей аудитории. Интересно ли вам коротко созвониться?")
elif page=="Маркетинг":
    st.subheader("Идеи повторных продаж")
    st.write("Напоминание о повторном визите · комплект сопутствующих товаров · бонус за рекомендацию · персональное предложение по истории покупок.")
    st.caption("Перед запуском проверьте себестоимость и считайте прибыль после переменных затрат, а не только выручку.")
elif page=="Перезагрузка":
    st.subheader("Перезагрузка")
    st.write("Вдохните на 4 счёта, выдохните на 6. Повторите несколько раз.")
    st.markdown("#### Музыка для отдыха")
    tracks = sorted((f for f in MUSIC_DIR.glob("*") if f.is_file() and f.suffix.lower() in {".mp3", ".wav", ".ogg"}), key=lambda f: f.name.lower()) if MUSIC_DIR.exists() else []
    if not tracks:
        st.info("Добавьте свои любимые мелодии в папку assets/music/")
    else:
        selected = st.selectbox("Выберите мелодию", tracks, format_func=lambda f: f.stem, key="music_track")
        st.caption(f"Текущая мелодия: {selected.stem}")
        st.audio(selected.read_bytes(), format={".mp3":"audio/mpeg", ".wav":"audio/wav", ".ogg":"audio/ogg"}[selected.suffix.lower()], autoplay=False)
        st.caption("Нажмите ▶ для воспроизведения. Пауза и громкость доступны в стандартном аудиоплеере браузера.")
    st.markdown("#### Игра с пузырьками")
    st.components.v1.html("<section style='text-align:center;background:#edf5f2;padding:22px;border-radius:18px'><p>Вы справляетесь. Один шаг за раз.</p><div id='score'>Пузырьки: 0</div><div id='game' style='height:250px;position:relative'></div><button onclick='start()'>Начать заново</button><script>let n=0;function start(){n=0;let g=document.getElementById('game');g.innerHTML='';for(let i=0;i<18;i++){let b=document.createElement('button');b.innerText='';b.style=`position:absolute;left:${Math.random()*90}%;top:${Math.random()*85}%;width:48px;height:48px;border:0;border-radius:50%;background:#83b9b1aa;cursor:pointer`;b.onclick=()=>{b.remove();document.getElementById('score').innerText='Пузырьки: '+(++n)};g.appendChild(b)}}</script></section>",height=400)
