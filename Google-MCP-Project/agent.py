
import asyncio

from fastmcp import Client
from langchain.mcp import MCPAdapter
from langchain.agents import create_agent
from langchain_ollama import ChatOllama

MCP_URL = "http://localhost:8000/mcp"

# Local Ollama model
llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0,
    num_ctx=2048,
    num_predict=128,
    keep_alive="10m",
)

SYSTEM_PROMPT = """
You are a helpful AI Email Assistant.

You can use the available MCP tools.
Use whoami when the user asks which Google account is connected.
Keep answers short and accurate.
Never invent account details.
Do not claim an email was sent unless the sending tool confirms it.
"""

async def main():

    # Connect to Dockerized MCP server with OAuth
    mcp_client = Client(
        MCP_URL,
        auth="oauth",
    )

    async with MCPAdapter(mcp_client) as adapter:

        # Discover MCP tools
        all_tools = await adapter.list_tools()

        print("\nConnected to Google MCP Server!")
        print("\nAvailable MCP tools:")

        for tool in all_tools:
            print("-", tool.name)

        # First test: expose only whoami
        test_tools = [
            tool for tool in all_tools
            if tool.name == "whoami"
        ]

        if not test_tools:
            print("Error: whoami tool was not found.")
            return

        # Create LangChain agent
        agent = create_agent(
            model=llm,
            tools=test_tools,
            system_prompt=SYSTEM_PROMPT,
        )

        print("\nAI Email Assistant is ready!")
        print("Type 'exit' to stop.")

        while True:

            query = input("\nYou: ").strip()

            if query.lower() in ["exit", "quit"]:
                break

            if not query:
                continue

            try:
                result = await asyncio.wait_for(
                    agent.ainvoke(
                        {
                            "messages": [
                                {
                                    "role": "user",
                                    "content": query
                                }
                            ]
                        },
                        config={"recursion_limit": 4},
                    ),
                    timeout=120,
                )

                print("\nAssistant:")
                print(result["messages"][-1].content)

            except asyncio.TimeoutError:
                print("Request timed out. Try again.")

            except Exception as error:
                print(f"Error: {error}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nAssistant stopped.")
