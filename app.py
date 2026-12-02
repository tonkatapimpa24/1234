import streamlit as st
import requests
import pandas as pd
from datetime import date

st.set_page_config(
    page_title="Учителски асистент и чат бот",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Персонализиран CSS за по-модерен външен вид
st.markdown("""
<style>
    .hero-banner {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        padding: 1.8rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
    }
    .hero-banner h1 {
        color: white;
        margin: 0;
        font-size: 2rem;
    }
    .hero-banner p {
        color: #e0f2fe;
        margin: 0.4rem 0 0 0;
        font-size: 1.05rem;
    }
    div[data-testid="metric-container"] {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 1rem;
        border-radius: 12px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.03);
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        border-radius: 8px 8px 0 0;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Инициализиране на паметта
if "messages" not in st.session_state:
    st.session_state.messages = []
if "students" not in st.session_state:
    st.session_state.students = []
if "grades" not in st.session_state:
    st.session_state.grades = []
if "lessons" not in st.session_state:
    st.session_state.lessons = []

quick_prompt = None

# Странично меню
with st.sidebar:
    st.markdown("### ⚙️ Настройки на асистента")
    model = st.selectbox("🤖 AI Модел", ["openai", "mistral", "llama"])
    system_prompt = st.text_area(
        "📋 Роля и инструкции", 
        value="Ти си опитен и вдъхновяващ учителски асистент. Помагаш за подготовка на уроци, тестове, обяснения и идеи за преподаване на български език.",
        height=110
    )
    
    st.divider()
    st.markdown("### ⚡ Бързи AI инструменти")
    topic = st.text_input("Тематика / Урок:", placeholder="напр. Дроби за 5. клас")
    
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        if st.button("📝 Тест", use_container_width=True):
            if topic:
                quick_prompt = f"Създай кратък тест с 5 въпроса с избираем отговор и верен ключ на тема: {topic}."
            else:
                st.toast("⚠️ Въведи тема първо!", icon="⚠️")
    with col_b2:
        if st.button("📚 План", use_container_width=True):
            if topic:
                quick_prompt = f"Направи структуриран план за учебен час (цели, увод, основна част, упражнение) на тема: {topic}."
            else:
                st.toast("⚠️ Въведи тема първо!", icon="⚠️")

    if st.button("💡 Обясни просто на ученик", use_container_width=True):
        if topic:
            quick_prompt = f"Обясни темата '{topic}' по лесен, интересен и разбираем за ученици начин с примери от ежедневието."
        else:
            st.toast("⚠️ Въведи тема първо!", icon="⚠️")

    st.divider()
    if st.button("🗑️ Изчисти разговора", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Модерен банер в горната част
st.markdown("""
<div class="hero-banner">
    <h1>🎓 Учителски асистент и чат бот</h1>
    <p>Интелигентен помощник за планиране на уроци, оценяване и работа с ученици</p>
</div>
""", unsafe_allow_html=True)

# Бърза статистика (KPI карти)
avg_grade = round(pd.DataFrame(st.session_state.grades)["Оценка"].mean(), 2) if st.session_state.grades else 0.00
m1, m2, m3, m4 = st.columns(4)
m1.metric("👩‍🎓 Ученици", len(st.session_state.students))
m2.metric("📊 Вписани оценки", len(st.session_state.grades))
m3.metric("⭐ Среден успех", f"{avg_grade:.2f}" if avg_grade > 0 else "—")
m4.metric("📖 Планирани уроци", len(st.session_state.lessons))

st.write("")

# Основни раздели
tab_chat, tab_students, tab_grades, tab_lessons = st.tabs([
    "💬 AI Чатбот", 
    "👩‍🎓 Ученици", 
    "📊 Оценки", 
    "📖 Уроци"
])

# --- ТАБ 1: AI ЧАТБОТ ---
with tab_chat:
    chat_container = st.container(border=True)
    with chat_container:
        if not st.session_state.messages:
            st.info("👋 Здравей! Задай въпрос по-долу или избери тема от страничното меню, за да генерирам тест или план на урок.")
        for message in st.session_state.messages:
            avatar = "🧑‍🏫" if message["role"] == "user" else "🎓"
            with st.chat_message(message["role"], avatar=avatar):
                st.markdown(message["content"])

    chat_input = st.chat_input("Напиши въпрос или поискай помощ за урок...")
    prompt = quick_prompt or chat_input

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with chat_container:
            with st.chat_message("user", avatar="🧑‍🏫"):
                st.markdown(prompt)

            with st.chat_message("assistant", avatar="🎓"):
                with st.spinner("Подготвям отговора..."):
                    messages_payload = [{"role": "system", "content": system_prompt}] + [
                        {"role": m["role"], "content": m["content"]}
                        for m in st.session_state.messages
                    ]
                    try:
                        res = requests.post(
                            "https://pollinations.ai",
                            json={"messages": messages_payload, "model": model}
                        )
                        response = res.text
                    except Exception as e:
                        response = f"Грешка при свързване: {e}"
                    
                    st.markdown(response)

        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()

# --- ТАБ 2: УЧЕНИЦИ ---
with tab_students:
    col_form, col_table = st.columns([1, 2], gap="large")
    
    with col_form:
        with st.container(border=True):
            st.subheader("➕ Нов ученик")
            with st.form("add_student_form", clear_on_submit=True):
                s_name = st.text_input("Име и фамилия *")
                s_class = st.text_input("Клас", placeholder="напр. 5А")
                s_note = st.text_area("Индивидуални бележки", height=80)
                submitted = st.form_submit_button("Добави в списъка", type="primary", use_container_width=True)
                
                if submitted:
                    if s_name.strip():
                        st.session_state.students.append({
                            "Име": s_name.strip(),
                            "Клас": s_class.strip() if s_class else "—",
                            "Бележка": s_note.strip() if s_note else "—"
                        })
                        st.toast(f"✅ {s_name} е добавен!", icon="✅")
                        st.rerun()
                    else:
                        st.error("Моля, въведи име на ученика.")

    with col_table:
        with st.container(border=True):
            st.subheader("📋 Списък на класа")
            if st.session_state.students:
                df_students = pd.DataFrame(st.session_state.students)
                st.dataframe(df_students, use_container_width=True, hide_index=True)
                csv_students = df_students.to_csv(index=False).encode("utf-8-sig")
                st.download_button("📥 Експорт в CSV", csv_students, "uchenici.csv", "text/csv")
            else:
                st.info("Все още няма добавени ученици. Използвай формата вляво.")

# --- ТАБ 3: ОЦЕНКИ ---
with tab_grades:
    col_g_form, col_g_view = st.columns([1, 2], gap="large")
    
    with col_g_form:
        with st.container(border=True):
            st.subheader("✍️ Вписване на оценка")
            if not st.session_state.students:
                st.warning("Първо добави ученици в раздел '👩‍🎓 Ученици'.")
            else:
                student_names = [s["Име"] for s in st.session_state.students]
                with st.form("add_grade_form", clear_on_submit=True):
                    g_student = st.selectbox("Ученик", student_names)
                    g_subject = st.text_input("Предмет / Тема", placeholder="напр. Контролно - Дроби")
                    g_value = st.select_slider("Оценка", options=[2, 3, 4, 5, 6], value=6)
                    g_date = st.date_input("Дата", value=date.today())
                    submitted_grade = st.form_submit_button("Запиши оценка", type="primary", use_container_width=True)
                    
                    if submitted_grade:
                        st.session_state.grades.append({
                            "Ученик": g_student,
                            "Предмет / Тема": g_subject if g_subject else "Текуща оценка",
                            "Оценка": g_value,
                            "Дата": str(g_date)
                        })
                        st.toast(f"✅ Записана оценка {g_value} на {g_student}!", icon="✅")
                        st.rerun()

    with col_g_view:
        with st.container(border=True):
            st.subheader("📊 Дневник и среден успех")
            if st.session_state.grades:
                df_grades = pd.DataFrame(st.session_state.grades)
                st.dataframe(df_grades, use_container_width=True, hide_index=True)
                
                st.markdown("##### 📈 Среден успех по ученици")
                avg_df = df_grades.groupby("Ученик")["Оценка"].mean().reset_index()
                avg_df["Оценка"] = avg_df["Оценка"].round(2)
                avg_df.rename(columns={"Оценка": "Среден успех"}, inplace=True)
                st.dataframe(avg_df, use_container_width=True, hide_index=True)

                csv_grades = df_grades.to_csv(index=False).encode("utf-8-sig")
                st.download_button("📥 Експорт на оценките (CSV)", csv_grades, "ocenki.csv", "text/csv")
            else:
                st.info("Няма вписани оценки.")

# --- ТАБ 4: УРОЦИ ---
