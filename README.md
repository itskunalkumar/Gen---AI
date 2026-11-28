<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:6957d9,50:477fba,100:6ee7f9&height=220&section=header&text=Gen-AI%20Lab&fontSize=62&fontColor=ffffff&animation=fadeIn&fontAlignY=36&desc=From%20first%20prompt%20to%20multi-agent%20systems&descAlignY=58&descSize=20" alt="Gen-AI Lab banner" />

<a href="https://git.io/typing-svg"><img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1200&color=6EE7F9&center=true&vCenter=true&width=720&lines=LangChain+%7C+LangGraph+%7C+RAG+%7C+MCP;Agents+that+think%2C+remember+and+ask+for+approval;21+notebooks.+6+apps.+3+full+projects.;Built+with+Gemini%2C+Groq+and+Ollama" alt="Typing SVG" /></a>

<br/>

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-6957D9?style=for-the-badge&logo=langgraph&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-000000?style=for-the-badge&logo=ollama&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-FF6446?style=for-the-badge&logoColor=white)
![MCP](https://img.shields.io/badge/FastMCP-0A66C2?style=for-the-badge&logoColor=white)

</div>

---

## ✨ What is this?

A hands-on **Generative AI learning lab** that grows from a single LLM call into production-style agent systems. Every step is runnable code: notebooks to learn the idea, Streamlit apps to see it working, and full projects that put it all together.

```text
  Prompt  ──▶  Chain  ──▶  Memory  ──▶  Agent  ──▶  RAG  ──▶  LangGraph  ──▶  Multi-Agent  ──▶  MCP
```

<table>
<tr>
<td align="center" width="25%"><h2>21</h2><sub>Learning notebooks</sub></td>
<td align="center" width="25%"><h2>6</h2><sub>Streamlit / CLI apps</sub></td>
<td align="center" width="25%"><h2>3</h2><sub>Full projects</sub></td>
<td align="center" width="25%"><h2>3</h2><sub>LLM providers</sub></td>
</tr>
</table>

---

## 🚀 Flagship projects

### ✦ NOVA: AI Blog Studio (`blog_generator_agent/`)

A **multi-agent writing team** with a human in the loop. A Researcher, a Writer and an Editor collaborate on a blog post, and the workflow **pauses for your approval** after research and after the draft. You can approve or send feedback back to the agent, and each revision loop is capped at 3 draft revisions.

```mermaid
flowchart LR
    S([Start]) --> R[🔎 Researcher Agent]
    R --> HR{{👤 Review research}}
    HR -- revise + feedback --> R
    HR -- approve --> W[📝 Writer Agent]
    W --> HD{{👤 Review draft}}
    HD -- revise + feedback --> W
    HD -- approve / max revisions --> E[✨ Editor Agent]
    E --> F([Final blog .md])
```

| Piece | What it does |
|---|---|
| `graph.py` | LangGraph `StateGraph` with `interrupt()` for human review and conditional routing |
| `agents.py` | Researcher, Writer and Editor prompts, running on Groq (`openai/gpt-oss-20b`) |
| `state.py` | Typed workflow state (topic, audience, research, draft, feedback, revisions) |
| `app.py` | Animated dark-mode Streamlit UI with a stage tracker, review forms and a `.md` download |

```bash
cd blog_generator_agent
echo "GROQ_API_KEY=your_key" > .env
streamlit run app.py
```

### 📧 Secure Google MCP Assistant (`Google-MCP-Project/`)

An **email assistant powered by the Model Context Protocol**. A FastMCP server sits behind **Google OAuth** and exposes tools (`whoami`, `send_email_tool`). A LangChain agent running on a **local Ollama model** (`qwen2.5:3b`) discovers and calls those tools, through either a CLI or a Streamlit chat UI.

```mermaid
flowchart LR
    U[👤 User] --> UI[Streamlit / CLI]
    UI --> A[LangChain Agent<br/>Ollama qwen2.5:3b]
    A -- MCP over HTTP + OAuth --> M[🐳 FastMCP Server<br/>Google OAuth]
    M --> G[(Gmail SMTP)]
```

- 🔐 Google OAuth through FastMCP's `GoogleProvider`
- 🐳 Server ships with a `Dockerfile` and `docker-compose.yml`
- 🧠 Fully local LLM, no paid API needed for the agent

```bash
cd Google-MCP-Project
docker compose up --build          # start the MCP server on :8000
python agent.py                    # CLI assistant
streamlit run streamlit_app.py     # chat UI
```

### 🔑 MCP Server Playground (`MCP-Server/`)

A progression through MCP fundamentals:

| File | Concept |
|---|---|
| `mcp_server.py` | The simplest possible MCP server (an `add` tool over streamable HTTP) |
| `token_generator.py` | Issues signed **JWT** access tokens |
| `auth_mcp_server.py` | MCP server that verifies JWTs (issuer, audience, algorithm) |
| `google_mcp_server.py`, `send_email.py` | Google-authenticated server with a Gmail send tool |
| `mcp_server.ipynb` | Notebook walkthrough |

---

## 📓 Learning path (`notebooks/`)

Follow the numbers. Each notebook adds one concept on top of the last.

| # | Notebook | You learn |
|---|---|---|
| 01 | `basic_langchain_with_openAI` | Calling LLMs from LangChain (Gemini, Ollama) |
| 02 | `prompt_chain` | Prompt templates, output parsers, chaining |
| 03 | `basic_memory_with_langchain` | Giving a chatbot memory |
| 04 | `structured_output` | Typed LLM output with Pydantic |
| 05 | `learn_ollama_app` | Running models locally with Ollama |
| 06 | `groq_langchain` | Ultra-fast inference with Groq |
| 07 | `streaming_response` | Token-by-token streaming |
| 08 | `basic_agents` | Your first tool-calling agent |
| 09 | `google_search_agent` | Agent with live web search (Serper) |
| 10 | `AI_agent_with_memory` | Agents with checkpointed memory |
| 11 | `rag_load_document` | Loading PDFs and documents |
| 12 | `rag_data_splitter` | Chunking strategies |
| 13 | `vector_embeddings` | Embeddings and ChromaDB |
| 14 | `rag_based_pdf_qna_bot` | End-to-end PDF Q&A |
| 15 | `rag_ai_agent` | RAG as an agent tool |
| 16 | `pydantic_data_validation` | Pydantic essentials |
| 17 | `basic_langgraph` | Nodes, edges and state |
| 18 | `langgraph_qna_bot` | A stateful chatbot graph |
| 19 | `multi_ai_agent` | Multiple cooperating agents |
| 20 | `rag_with_pipeline` | RAG as a LangGraph pipeline |
| 21 | `human_in_the_loop` | Pausing a graph for human approval |

---

## 🧩 Mini apps (`apps/`)

Runnable versions of the ideas above.

| App | What it is | Stack |
|---|---|---|
| `1_qna_bot.py` | **AskBuddy**, a personal Q&A bot | Streamlit, Gemini 2.5 Flash |
| `2_google_agent.py` | Web-searching agent | Groq, Google Serper |
| `3_qna_chat_with_groq.py` | Streaming chat with memory | Groq, Streamlit |
| `4_build_sql_ai_agent.py` | Manage a SQLite task list in plain English (create, update, delete, query) | LangChain SQL toolkit, Groq |
| `5_rag_agent.py` | Upload PDFs and chat with them | Gemini embeddings, Groq `gpt-oss-120b` |
| `6_langgraph_qna_bot.py` | Chatbot built as a LangGraph | LangGraph, Groq |

```bash
streamlit run apps/1_qna_bot.py
```

---

## 🗂️ Repository structure

```text
Gen---AI/
├── 📓 notebooks/               # 21 step-by-step learning notebooks
├── 🧩 apps/                    # 6 runnable Streamlit / CLI apps
├── ✦  blog_generator_agent/    # NOVA: multi-agent blog studio (LangGraph + Groq)
├── 📧 Google-MCP-Project/      # OAuth-secured MCP email assistant (Docker + Ollama)
├── 🔑 MCP-Server/              # MCP basics, JWT auth and Google auth servers
└── 📦 data/                    # Sample PDFs, CSV and text used by the notebooks
```

---

## ⚡ Quick start

**1. Clone**

```bash
git clone https://github.com/itskunalkumar/Gen---AI.git
cd Gen---AI
```

**2. Create an environment and install**

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r MCP-Server/requirements.txt
```

**3. Add your keys** in a `.env` file. You only need the ones for the part you are running.

| Variable | Used by |
|---|---|
| `GOOGLE_API_KEY` | Gemini notebooks and apps (chat and embeddings) |
| `GROQ_API_KEY` | Groq notebooks, apps and NOVA |
| `SERPER_API_KEY` | Web search agents |
| `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `MCP_SERVER_URL` | Google OAuth MCP server |
| `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD` | Email-sending tool |
| `JWT_SECRET_KEY`, `JWT_ALGO` | JWT-secured MCP server |

**4. Run something**

```bash
jupyter notebook notebooks/            # learn
streamlit run apps/5_rag_agent.py      # chat with your PDFs
```

For the local-LLM projects, install [Ollama](https://ollama.com) and run `ollama pull qwen2.5:3b`.

---

## 🛠️ Tech stack

| Area | Tools |
|---|---|
| **Frameworks** | LangChain, LangGraph, FastMCP |
| **LLMs** | Google Gemini, Groq (`gpt-oss`), Ollama (`qwen2.5`) |
| **RAG** | ChromaDB, Google embeddings, PyPDF, text splitters |
| **Validation** | Pydantic |
| **Auth** | Google OAuth, JWT |
| **UI** | Streamlit |
| **DevOps** | Docker, Docker Compose |

---

## 🔥 Concepts covered

`Prompt engineering` · `Chains` · `Memory` · `Structured output` · `Streaming` · `Tool calling` · `ReAct-style agents` · `RAG` · `Embeddings` · `Vector stores` · `LangGraph state machines` · `Human-in-the-loop` · `Multi-agent orchestration` · `Text-to-SQL` · `Model Context Protocol` · `OAuth and JWT auth` · `Containerisation`

---

## 🗺️ Roadmap

- [ ] Add a top-level `requirements.txt` trimmed to what the notebooks need
- [ ] Persistent checkpointing (SQLite / Postgres) for the NOVA workflow
- [ ] Give the MCP agent the `send_email_tool` after more testing with local models
- [ ] Screenshots and a short demo GIF for each app

---

## 👨‍💻 About the author

<div align="center">

**Kunal Kumar**, mechanical engineer turned data and GenAI builder.

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/kunalbtech2024/)
[![GitHub](https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/itskunalkumar)

*If this repo helped you learn something, drop a ⭐. It keeps me building.*

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:6ee7f9,50:477fba,100:6957d9&height=120&section=footer" alt="footer" />

</div>
