## LLM
## Google Search TOols
## Agent
## Memory
## Streaming
## Web Interface


from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_community.utilities import GoogleSerperAPIWrapper
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver
import streamlit as st

groq_llm = ChatGroq(model="openai/gpt-oss-20b", streaming=True)
search = GoogleSerperAPIWrapper()
thread_config = {"configurable": {"thread_id": "3"}}

if "memory" not in st.session_state:
    st.session_state.memory = MemorySaver()
if "history" not in st.session_state:
    st.session_state.history = []

agent = create_agent(
    model = groq_llm,
    tools = [search.run],
    checkpointer= st.session_state.memory,
    system_prompt = "You are a helpful assistant that answers questions based on the context of the search query.",
)

##Building Web Interface....
st.subheader("QuickAnswer - Answers at the speed of thought")

for message in st.session_state.history:
    role = message["role"]
    content = message["content"]
    st.chat_message(role).markdown(content)


query = st.chat_input("Ask a question")
if query:
    st.chat_message("User").markdown(query)
    st.session_state.history.append({"role": "user", "content": query})
    
    
    response = agent.stream({"messages": [{"role": "user", "content": query}]},
                thread_config,
                stream_mode = "messages",
    )
    
    ai_container = st.chat_message("Assistant")
    with ai_container:
        space = st.empty()
        
        message = ""
        for chunk in response:
            message += chunk[0].content
            space.write(message)

        st.session_state.history.append({"role": "assistant", "content": message})
    
    
