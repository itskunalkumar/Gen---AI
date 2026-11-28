from dotenv import load_dotenv
load_dotenv()

from pydantic import BaseModel
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver
from typing import Annotated

class ChatState(BaseModel):
    messages: Annotated[list,add_messages]
        
llm = ChatGroq(model= "openai/gpt-oss-20b")

def chatBotNode(state:ChatState):
    resp = llm.invoke(state.messages)
    state.messages = [resp]
    return state

memory = InMemorySaver()

graph = StateGraph(ChatState)
graph.add_node("chatBot", chatBotNode)
graph.add_edge(START, "chatBot")
graph.add_edge("chatBot", END)
graph = graph.compile(checkpointer=memory)

while True:
    query = input("User: ")
    if query.lower() in ["quit","exit","bye"]:
        print("Thanks for using me !")
        break
    
    resp = graph.invoke(
    {"messages":[{"role":"user", "content":query}]},
    {"configurable":{"thread_id":"my_bot"}}
    )

    ans = resp["messages"][-1].content
    print("AI: ",ans)