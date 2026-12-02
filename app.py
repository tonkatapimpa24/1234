import streamlit as st
import requests
import pandas as pd
from datetime import date

st.set_page_config(page_title="Учителски асистент и чат бот", page_icon="🎓", layout="wide")
st.title("🎓 Учителски асистент и чат бот")

# Инициализиране на паметта за чата, учениците, оценките и уроците
if "messages" not in st.session_state:
    st.session_state.messages = []
if "students" not in st.session_state:
    st.session_state.students = []
if "grades" not in st.session_state:
    st.session_state.grades = []
if "lessons" not in st.session_state:
    st.session_state.lessons = []

quick_prompt = None

# Странично меню за настройки на AI и бързи инструменти
with st.sidebar:
    st.header("⚙️ AI Настройки")
    model = st.selectbox("Модел", ["openai", "mistral", "llama"])
    system_prompt = st.text_area(
        "Системни инструкции", 
        value="Ти си полезен учителски асистент. Помагаш за подготовка на уроци, тестове, обяснения и идеи за преподаване на български език."
    )
    
    st.divider()
    st.header("⚡ Бързи AI инструменти")
    topic = st.text_input("Тематика за генериране:", placeholder="напр. Дроби за 5. клас")
    
    if st.button("📝 Създай тест", use_container_width=True):
        if topic:
            quick_prompt = f"Създай кратък тест с 5 въпроса с избираем отговор и верен ключ на тема: {topic}."
        else:
            st.warning("Въведи тема по-горе!")

    if st.button("📚 План на урок", use_container_width=True):
        if topic:
            quick_prompt = f"Направи структуриран план за учебен час (цели, увод, основна част, упражнение) на тема: {topic}."
        else:
            st.warning("Въведи тема по-горе!")

    if st.button("💡 Обясни просто", use_container_width=True):
        if topic:
            quick_prompt = f"Обясни темата '{topic}' по лесен, интересен и разбираем за ученици начин с примери от ежедневието."
        else:
            st.warning("Въведи тема по-горе!")

    st.divider()
    if st.button("🗑️ Изчисти чата", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Основни раздели (табове)
tab_chat, tab_students, tab_grades, tab_lessons = st.tabs([
    "💬 AI Чатбот", 
    "👩‍🎓 Ученици", 
    "📊 Оценки", 
    "📖 Уроци"
])

# --- ТАБ 1: AI ЧАТБОТ ---
with tab_chat:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    chat_input = st.chat_input("Задай въпрос или поискай помощ за урок...")
    prompt = quick_prompt or chat_input

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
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

# --- ТАБ 2: УЧЕНИЦИ ---
with tab_students:
    st.subheader("Списък с ученици")
    with st.form("add_student_form", clear_on_submit=True):
        col1, col2, col3 = st.columns([2, 1, 2])
        s_name = col1.text_input("Име и фамилия *")
        s_class = col2.text_input("Клас", placeholder="напр. 5А")
        s_note = col3.text_input("Бележка (по желание)")
        submitted = st.form_submit_button("➕ Добави ученик")
        
        if submitted:
            if s_name.strip():
                st.session_state.students.append({
                    "Име": s_name.strip(),
                    "Клас": s_class.strip(),
                    "Бележка": s_note.strip()
                })
                st.success(f"Ученикът {s_name} е добавен!")
            else:
                st.error("Моля, въведи име на ученика.")

    if st.session_state.students:
        df_students = pd.DataFrame(st.session_state.students)
        st.dataframe(df_students, use_container_width=True)
        
        csv_students = df_students.to_csv(index=False).encode("utf-8-sig")
        st.download_button("📥 Изтегли списъка (CSV)", csv_students, "uchenici.csv", "text/csv")
    else:
        st.info("Все още няма добавени ученици.")

# --- ТАБ 3: ОЦЕНКИ ---
with tab_grades:
    st.subheader("Вписване и преглед на оценки")
    if not st.session_state.students:
        st.warning("Първо добави поне един ученик в раздел '👩‍🎓 Ученици', за да му пишеш оценки.")
    else:
        student_names = [s["Име"] for s in st.session_state.students]
        with st.form("add_grade_form", clear_on_submit=True):
            col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
            g_student = col1.selectbox("Избери ученик", student_names)
            g_subject = col2.text_input("Предмет / Тема", placeholder="напр. Математика - Тест")
            g_value = col3.selectbox("Оценка", [6, 5, 4, 3, 2])
            g_date = col4.date_input("Дата", value=date.today())
            submitted_grade = st.form_submit_button("➕ Запиши оценка")
            
            if submitted_grade:
                st.session_state.grades.append({
                    "Ученик": g_student,
                    "Предмет / Тема": g_subject if g_subject else "Обща",
                    "Оценка": g_value,
                    "Дата": str(g_date)
                })
                st.success(f"Записана оценка {g_value} на {g_student}!")

    if st.session_state.grades:
        df_grades = pd.DataFrame(st.session_state.grades)
        st.dataframe(df_grades, use_container_width=True)
        
        st.markdown("#### 📈 Среден успех по ученици")
        avg_df = df_grades.groupby("Ученик")["Оценка"].mean().reset_index()
        avg_df["Оценка"] = avg_df["Оценка"].round(2)
        avg_df.rename(columns={"Оценка": "Среден успех"}, inplace=True)
        st.dataframe(avg_df, use_container_width=True)

        csv_grades = df_grades.to_csv(index=False).encode("utf-8-sig")
        st.download_button("📥 Изтегли оценките (CSV)", csv_grades, "ocenki.csv", "text/csv")

# --- ТАБ 4: УРОЦИ ---
with tab_lessons:
    st.subheader("Планиране и дневник на уроците")
    with st.form("add_lesson_form", clear_on_submit=True):
        col1, col2, col3 = st.columns([2, 1, 1])
        l_title = col1.text_input("Тема на урока *")
        l_subject = col2.text_input("Предмет / Клас", placeholder="напр. История 6Б")
        l_date = col3.date_input("Дата на провеждане", value=date.today())
        l_content = st.text_area("План, цели и бележки към урока")
        submitted_lesson = st.form_submit_button("➕ Запази урок")
        
        if submitted_lesson:
            if l_title.strip():
                st.session_state.lessons.append({
                    "Дата": str(l_date),
                    "Предмет / Клас": l_subject,
                    "Тема": l_title.strip(),
                    "План и бележки": l_content.strip()
                })
                st.success(f"Урокът '{l_title}' е запазен!")
            else:
                st.error("Моля, въведи тема на урока.")

    if st.session_state.lessons:
        for i, lesson in enumerate(reversed(st.session_state.lessons)):
            with st.expander(f"📅 {lesson['Дата']} | {lesson['Предмет / Клас']} — {lesson['Тема']}"):
                st.write(lesson["План и бележки"] if lesson["План и бележки"] else "Няма добавени бележки.")
        
        df_lessons = pd.DataFrame(st.session_state.lessons)
        csv_lessons = df_lessons.to_csv(index=False).encode("utf-8-sig")
        st.download_button("📥 Изтегли всички уроци (CSV)", csv_lessons, "uroci.csv", "text/csv")
    else:
        st.info("Все още няма добавени уроци.")
