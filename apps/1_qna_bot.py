from dotenv import load_dotenv
load_dotenv()  

from langchain_google_genai import ChatGoogleGenerativeAI
import streamlit as st

google_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

st.title("🤖 AskBuddy - Your Personal Q&A Bot")
st.markdown("My Q&A bot is powered by Google Gemini and Langchain")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    role = message["role"]
    content = message["content"]
    st.chat_message(role).markdown(content)

query = st.chat_input("Ask me anything:")
if query:
    st.session_state.messages.append({"role": "user", "content": query})
    st.chat_message("user").markdown(query)
    
    response = google_llm.invoke(query)
    
    st.chat_message("assistant").markdown(response.content)
    st.session_state.messages.append({"role": "assistant", "content": response.content})

