from dotenv import load_dotenv
load_dotenv()


from langchain_community.utilities import GoogleSerperAPIWrapper
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver


groq_llm = ChatGroq(model = "openai/gpt-oss-20b")
search = GoogleSerperAPIWrapper()


agent = create_agent(
    model = groq_llm,
    tools = [search.run],
    checkpointer= MemorySaver(),
    system_prompt = "You are a helpful assistant that answers questions based on the context of the search query."
)


thread_config = {"configurable": {"thread_id": "2"}}


while True:
    query = input("User:")
    if query.lower() == "exit":
        print("Goodbye! 👋")
        break
    
    
    response = agent.invoke({"messages": [{"role": "user", "content": query}]},
    thread_config,
    )
    print("AI:",  response["messages"][-1].content)