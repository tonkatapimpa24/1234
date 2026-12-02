import streamlit as st
import requests

st.set_page_config(page_title="Учителски асистент и чат бот", page_icon="🎓")
st.title("🎓 Учителски асистент и чат бот")

if "messages" not in st.session_state:
    st.session_state.messages = []

quick_prompt = None

with st.sidebar:
    st.header("Настройки")
    model = st.selectbox("Модел", ["openai", "mistral", "llama"])
    system_prompt = st.text_area(
        "Системни инструкции", 
        value="Ти си полезен учителски асистент. Помагаш за подготовка на уроци, тестове, обяснения и идеи за преподаване на български език."
    )
    
    st.divider()
    st.header("⚡ Бързи инструменти")
    topic = st.text_input("Въведи тема или предмет:", placeholder="напр. Дроби за 5. клас")
    
    if st.button("📝 Създай тест", use_container_width=True):
        if topic:
            quick_prompt = f"Създай кратък тест с 5 въпроса с избираем отговор и верен ключ на тема: {topic}."
        else:
            st.warning("Моля, първо въведи тема по-горе!")

    if st.button("📚 План на урок", use_container_width=True):
        if topic:
            quick_prompt = f"Направи структуриран план за учебен час (цели, увод, основна част, упражнение) на тема: {topic}."
        else:
            st.warning("Моля, първо въведи тема по-горе!")

    if st.button("💡 Обясни просто", use_container_width=True):
        if topic:
            quick_prompt = f"Обясни темата '{topic}' по лесен, интересен и разбираем за ученици начин с примери от ежедневието."
        else:
            st.warning("Моля, първо въведи тема по-горе!")

    st.divider()
    if st.button("🗑️ Изчисти чата", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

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
