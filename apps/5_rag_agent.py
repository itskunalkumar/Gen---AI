from dotenv import load_dotenv
load_dotenv()

from langchain_community.document_loaders import PyPDFLoader, PyPDFDirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_groq import ChatGroq
from langchain_community.vectorstores import InMemoryVectorStore
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
import streamlit as st

st.set_page_config(page_title="PDF Q&A", page_icon="💬")

## Data in st session
if "documents_uploaded" not in st.session_state:
    st.session_state.documents_uploaded = False
if "agent" not in st.session_state:
    st.session_state.agent = None
if "vector_db" not in st.session_state:
    st.session_state.vector_db = None
if "messages" not in st.session_state:
    st.session_state.messages = []
    
def process_document(path):

    ## load the documents
    loader = PyPDFDirectoryLoader(path)
    docs = loader.load()

    ## split the documents into chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    docs = splitter.split_documents(documents=docs)

    ## create the embeddings and VectorDB
    embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
    vector_db = InMemoryVectorStore.from_documents(
        documents = docs, 
        embedding=embeddings)

    ### create the agent :- tool,llm,prompt
    llm = ChatGroq(model="openai/gpt-oss-120b")

    @tool
    def retrieve_context(query:str):
        """
        Retrieve documents relevant to a query from the knowledge base.
        """
        docs = vector_db.similarity_search(query=query, k=3)
        context = "\n".join([doc.page_content for doc in docs])
        return context

    system_prompt = """
    You are a helpful assistant that answers questions
    using the retrieved PDF context.

    Always use retrieve_context for questions about the PDF.
    Answer only using the retrieved information.
    If information is not available, say that you don't know.
    Do not make up facts.
    """
    memory = InMemorySaver()


    agent = create_agent(
        model=llm,
        tools=[retrieve_context],
        system_prompt=system_prompt,
        checkpointer=memory,
    )

    st.session_state.agent = agent
    st.session_state.vector_db = vector_db
    st.session_state.documents_uploaded = True

## Upload UI
if not st.session_state.documents_uploaded:
    st.title("Upload your PDF documents")
    uploaded_files = st.file_uploader("Choose PDF files", accept_multiple_files=True, type=["pdf"])
    if uploaded_files:
        with st.spinner("Uploading and processing documents..."):
            path = "./doc_files/"
            for file in uploaded_files:
                with open(path + file.name, "wb") as f:
                    f.write(file.getvalue())
                            
            process_document(path)
            st.rerun()
            
## Chat UI
if st.session_state.documents_uploaded and st.session_state.agent:
    st.caption("Ask a question about the uploaded documents:")

    if not st.session_state.messages:
        with st.chat_message("assistant"):
            st.markdown("Hello! How can I help you today?")

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    query = st.chat_input("Ask a question about the uploaded documents...")
    if query:
        st.session_state.messages.append({"role": "user", "content": query})
        with st.chat_message("user"):
            st.markdown(query)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = st.session_state.agent.invoke(
                    {"messages": [{"role": "user", "content": query}]},
                    {"configurable": {"thread_id": "rag-agent"}},
                )
            answer = response["messages"][-1].content
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
