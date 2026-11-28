
import asyncio
from fastmcp import Client


async def main():

    async with Client(
        "http://localhost:8000/mcp",
        auth="oauth"
    ) as client:

        print("Connected to Google MCP Server!")

        # 1. Discover available tools
        tools = await client.list_tools()

        print("\nAvailable Tools:")

        for tool in tools:
            print(f"- {tool.name}")

        # 2. Get authenticated user details
        user_result = await client.call_tool("whoami")

        print("\nAuthenticated User:")
        print(user_result)

        # 3. Send email
        email_result = await client.call_tool(
            "send_email_tool",
            {
                "email": "YOUR_TEST_EMAIL@gmail.com",
                "subject": "My First Docker MCP Email",
                "body": """
                Hello!

                This email was sent using my
                Dockerized Google MCP Server.

                Regards,
                Kunal
                """
            }
        )

        print("\nEmail Result:")
        print(email_result)


if __name__ == "__main__":
    asyncio.run(main())
