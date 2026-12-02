import streamlit as st
import requests

st.set_page_config(page_title="Учителски асистент и чат бот", page_icon="🎓")
st.title("🎓 Учителски асистент и чат бот")

with st.sidebar:
    model = st.selectbox("Модел", ["openai", "mistral", "llama"])
    system_prompt = st.text_area(
        "Системни инструкции", 
        value="Ти си полезен учителски асистент. Помагаш за подготовка на уроци, тестове, обяснения и идеи за преподаване на български език."
    )
    if st.button("Изчисти чата"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Задай въпрос или поискай помощ за урок..."):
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
