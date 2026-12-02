import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="OpenAI Чатбот", page_icon="🤖")
st.title("🤖 OpenAI Чатбот")

with st.sidebar:
    api_key = st.text_input("OpenAI API Key", type="password", value=st.secrets.get("OPENAI_API_KEY", ""))
    model = st.selectbox("Модел", ["gpt-4o-mini", "gpt-4o", "o3-mini"])
    system_prompt = st.text_area("Системни инструкции", value="Ти си полезен асистент.")
    if st.button("Изчисти чата"):
        st.session_state.messages = []
        st.rerun()

if not api_key:
    st.info("Моля, въведи своя OpenAI API ключ в страничното меню, за да започнеш.")
    st.stop()

client = OpenAI(api_key=api_key)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Напиши съобщение..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        messages_payload = [{"role": "system", "content": system_prompt}] + [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages
        ]
        stream = client.chat.completions.create(
            model=model,
            messages=messages_payload,
            stream=True,
        )
        response = st.write_stream(stream)

    st.session_state.messages.append({"role": "assistant", "content": response})
