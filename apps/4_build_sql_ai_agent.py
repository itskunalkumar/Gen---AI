from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent
import streamlit as st

db = SQLDatabase.from_uri("sqlite:///tasks.db")
db.run("""
       CREATE TABLE IF NOT EXISTS tasks(
           id INTEGER PRIMARY KEY AUTOINCREMENT,
           title TEXT  NOT NULL,
           description TEXT,
           status TEXT CHECK(status IN ('pending', 'in progress', 'completed')) DEFAULT 'pending',
           created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
       );
""")

gorq_llm = ChatGroq(
    model="openai/gpt-oss-20b",
    reasoning_format="parsed",
    reasoning_effort="low",
)
toolkit = SQLDatabaseToolkit(db=db, llm=gorq_llm)
tools = toolkit.get_tools()
thread_config = {"configurable": {"thread_id": "4"}}
system_prompt = """
You are a task management assistant that interacts with a SQL database containing a 'tasks' table. 

TASK RULES:
1. Limit SELECT queries to 10 results max with ORDER BY created_at DESC
2. After CREATE/UPDATE/DELETE, confirm with SELECT query
3. Task timestamps are stored in UTC. When displaying created_at, convert it to the machine's local timezone with SQLite's datetime(created_at, 'localtime'); never display the raw UTC value.
4. If the user requests a list of tasks, present the output in a structured Markdown table with readable, title-cased column headers. Convert database column names to labels (for example, 'created_at' becomes 'Created At'); do not use lowercase or snake_case headers.

CRUD OPERATIONS:
    CREATE: INSERT INTO tasks(title, description, status)
    READ: SELECT * FROM tasks WHERE ... LIMIT 10
    UPDATE: UPDATE tasks SET status=? WHERE id=? OR title=?
    DELETE: DELETE FROM tasks WHERE id=? OR title=?

Table schema: id, title, description, status(pending/in_progress/completed), created_at.
"""

@st.cache_resource
def get_agent():
    agent = create_agent(
        model = gorq_llm,
        tools = tools,
        system_prompt = system_prompt,
        checkpointer= InMemorySaver(),
    )
    return agent

agent = get_agent()

st.subheader("📜 TaskBot - Manage your tasks with ease")
if "messages" not in st.session_state:
    st.session_state.messages = []
for message in st.session_state.messages:
    role = message["role"]
    content = message["content"]
    st.chat_message(role).markdown(content)

prompt = st.chat_input("Ask me mange your tasks")
if prompt:
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("assistant"):
        with st.spinner("🔄 Loading..."):
    
            response = agent.invoke(
                {"messages": [{"role": "user", "content": prompt}]},
                thread_config,
            )
            result =response["messages"][-1].content
            st.markdown(result)
            st.session_state.messages.append({"role": "assistant", "content": result})