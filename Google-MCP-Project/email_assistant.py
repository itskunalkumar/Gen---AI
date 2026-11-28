
import asyncio
import re

from fastmcp import Client
from langchain.mcp import MCPAdapter
from langchain_ollama import ChatOllama


# ==========================================
# CONFIGURATION
# ==========================================

MCP_URL = "http://localhost:8000/mcp"

llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0.2,
    num_ctx=2048,
    num_predict=300,
    keep_alive="10m",
)


# ==========================================
# EMAIL VALIDATION
# ==========================================

def valid_email(address):
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    return bool(re.match(pattern, address))


# ==========================================
# EMAIL GENERATION
# ==========================================

async def generate_email(subject, recipient, purpose):

    prompt = f"""
You are a professional email-writing assistant.

Write a professional, polite and concise email.

Recipient: {recipient}
Subject: {subject}
Instructions: {purpose}

Rules:
1. Return only the email body.
2. Do not include a subject line.
3. Do not invent facts or commitments.
4. Do not use placeholders.
5. Use a natural professional tone.
6. Keep the email concise.
7. End with:

Best regards,
Kunal

Return only the email body.
"""

    response = await asyncio.wait_for(
        llm.ainvoke(prompt),
        timeout=120,
    )

    body = response.content

    if not isinstance(body, str):
        body = str(body)

    body = body.strip()

    if body.lower().startswith("subject:"):
        body = body.split("\n", 1)[-1].strip()

    if not body:
        raise ValueError("Empty email draft generated.")

    return body


# ==========================================
# EMAIL PREVIEW
# ==========================================

def show_preview(recipient, subject, body):

    print("\n========== EMAIL PREVIEW ==========")

    print("\nTo:", recipient)
    print("Subject:", subject)

    print("\nBody:\n")
    print(body)

    print("\n===================================")


# ==========================================
# MANUAL EMAIL EDITING
# ==========================================

def edit_email_body(current_body):

    print("\nCurrent email body:\n")
    print(current_body)

    print("\nEnter your revised email below.")
    print("Type END on a new line when finished.")

    lines = []

    while True:

        line = input()

        if line.strip() == "END":
            break

        lines.append(line)

    new_body = "\n".join(lines).strip()

    if not new_body:
        print("Empty edit ignored. Keeping previous draft.")
        return current_body

    return new_body


# ==========================================
# MAIN APPLICATION
# ==========================================

async def main():

    print("\n======================================")
    print("          AI EMAIL ASSISTANT")
    print("======================================")

    client = Client(
        MCP_URL,
        auth="oauth",
    )

    async with MCPAdapter(client) as adapter:

        tools = await adapter.list_tools()

        print("\nConnected to Google MCP Server!")

        send_tool = next(
            (
                tool for tool in tools
                if tool.name == "send_email_tool"
            ),
            None,
        )

        if send_tool is None:
            print("send_email_tool not found.")
            return

        print("Email tool loaded successfully.")

        # ==================================
        # EMAIL LOOP
        # ==================================

        while True:

            print("\n========== NEW EMAIL ==========")

            recipient = input(
                "\nRecipient email (or exit): "
            ).strip()

            if recipient.lower() in ("exit", "quit"):
                break

            if not valid_email(recipient):
                print("Invalid email address.")
                continue

            subject = input(
                "Email subject: "
            ).strip()

            if not subject:
                print("Subject cannot be empty.")
                continue

            purpose = input(
                "What should the email communicate? "
            ).strip()

            if not purpose:
                print("Email purpose cannot be empty.")
                continue

            # ==================================
            # GENERATE FIRST DRAFT
            # ==================================

            try:

                print("\nGenerating email draft...")

                body = await generate_email(
                    subject,
                    recipient,
                    purpose,
                )

            except asyncio.TimeoutError:
                print("Email generation timed out.")
                continue

            except Exception as error:
                print("Draft generation error:", error)
                continue

            # ==================================
            # DRAFT REVIEW LOOP
            # ==================================

            while True:

                show_preview(
                    recipient,
                    subject,
                    body,
                )

                print("\n========== EMAIL OPTIONS ==========")
                print("1. Send email")
                print("2. Edit email manually")
                print("3. Regenerate email using AI")
                print("4. Cancel email")

                choice = input(
                    "\nChoose an option (1-4): "
                ).strip()

                # ==================================
                # OPTION 1: SEND EMAIL
                # ==================================

                if choice == "1":

                    approval = input(
                        "\nConfirm sending? Type YES: "
                    ).strip()

                    if approval != "YES":
                        print("\nSending cancelled.")
                        continue

                    try:

                        print("\nSending email through MCP...")

                        result = await asyncio.wait_for(
                            send_tool.ainvoke({
                                "email": recipient,
                                "subject": subject,
                                "body": body,
                            }),
                            timeout=60,
                        )

                        print("\n========== EMAIL RESULT ==========")
                        print(result)
                        print("===================================")

                    except asyncio.TimeoutError:

                        print(
                            "\nSending timed out. "
                            "Check Gmail and server logs "
                            "before retrying."
                        )

                    except Exception as error:

                        print("\nEmail sending failed:")
                        print(error)

                    break

                # ==================================
                # OPTION 2: MANUAL EDIT
                # ==================================

                elif choice == "2":

                    body = edit_email_body(body)

                    print("\nDraft updated successfully.")

                # ==================================
                # OPTION 3: REGENERATE WITH AI
                # ==================================

                elif choice == "3":

                    extra_instructions = input(
                        "\nHow should I improve the email? "
                    ).strip()

                    if not extra_instructions:
                        print("No instructions provided.")
                        continue

                    updated_purpose = (
                        purpose
                        + "\nAdditional instructions: "
                        + extra_instructions
                    )

                    try:

                        print("\nRegenerating email...")

                        body = await generate_email(
                            subject,
                            recipient,
                            updated_purpose,
                        )

                        print("\nNew draft generated.")

                    except asyncio.TimeoutError:

                        print("Regeneration timed out.")

                    except Exception as error:

                        print("Regeneration failed:", error)

                # ==================================
                # OPTION 4: CANCEL
                # ==================================

                elif choice == "4":

                    print("\nEmail cancelled.")
                    print("Nothing was sent.")
                    break

                else:

                    print("\nInvalid option. Select 1, 2, 3 or 4.")

    print("\nAI Email Assistant stopped.")


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nApplication stopped.")

    except Exception as error:
        print("\nApplication error:", error)
