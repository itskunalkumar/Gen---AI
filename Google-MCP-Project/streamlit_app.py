
import asyncio
import re
import threading

import streamlit as st

from fastmcp import Client
from langchain.mcp import MCPAdapter
from langchain_ollama import ChatOllama


# ==========================================
# CONFIGURATION
# ==========================================

MCP_URL = "http://localhost:8000/mcp"
MODEL_NAME = "qwen2.5:3b"


# ==========================================
# PERSISTENT MCP CONNECTION
# ==========================================

class MCPBridge:

    def __init__(self):

        self.loop = asyncio.new_event_loop()

        self.thread = threading.Thread(
            target=self._run_loop,
            daemon=True,
        )

        self.thread.start()

        self.client = None
        self.adapter = None
        self.tools = []
        self.send_tool = None

        self.run(self._connect(), timeout=180)

    def _run_loop(self):

        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    def run(self, coroutine, timeout=120):

        future = asyncio.run_coroutine_threadsafe(
            coroutine,
            self.loop,
        )

        return future.result(timeout=timeout)

    async def _connect(self):

        self.client = Client(
            MCP_URL,
            auth="oauth",
        )

        self.adapter = MCPAdapter(self.client)

        await self.adapter.__aenter__()

        self.tools = await self.adapter.list_tools()

        self.send_tool = next(
            (
                tool for tool in self.tools
                if tool.name == "send_email_tool"
            ),
            None,
        )

        if self.send_tool is None:
            raise RuntimeError("send_email_tool not found.")

    async def generate(self, subject, recipient, purpose):

        llm = ChatOllama(
            model=MODEL_NAME,
            temperature=0.2,
            num_ctx=2048,
            num_predict=250,
            keep_alive="10m",
        )

        prompt = f"""
You are a professional email-writing assistant.

Recipient: {recipient}
Subject: {subject}
User instructions: {purpose}

Write a polite, concise and professional email.

Rules:
- Return only the email body.
- Do not include a subject line.
- Do not invent dates, times, names or commitments.
- Do not use placeholders such as [Your Name].
- Do not invent facts.
- If the user has not provided a meeting time,
  ask about availability instead.
- End with:

Best regards,
Kunal

Return only the email body.
"""

        response = await llm.ainvoke(prompt)

        body = response.content

        if not isinstance(body, str):
            body = str(body)

        body = body.strip()

        if body.lower().startswith("subject:"):
            body = body.split("\n", 1)[-1].strip()

        if not body:
            raise ValueError("Empty email draft generated.")

        return body

    async def send_email(self, recipient, subject, body):

        if self.send_tool is None:
            raise RuntimeError("Email MCP tool is unavailable.")

        return await self.send_tool.ainvoke({
            "email": recipient,
            "subject": subject,
            "body": body,
        })


# ==========================================
# STREAMLIT PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Email Assistant",
    page_icon="📧",
    layout="wide",
)

st.title("📧 AI Email Assistant")

st.caption(
    "Powered by Qwen2.5 3B, LangChain, Ollama and Google MCP"
)


# ==========================================
# EMAIL VALIDATION
# ==========================================

def valid_email(address):

    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return bool(re.match(pattern, address))


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "recipient": "",
    "subject": "",
    "purpose": "",
    "draft_body": "",
    "email_sent": False,
    "send_result": "",
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# MCP CONNECTION
# ==========================================

@st.cache_resource
def get_mcp_bridge():

    return MCPBridge()


try:

    bridge = get_mcp_bridge()

    st.sidebar.success("Google MCP Connected")

    st.sidebar.write("Available MCP tools:")

    for tool in bridge.tools:
        st.sidebar.write(f"✓ {tool.name}")

    st.sidebar.success("Qwen2.5 3B configured")

except Exception as error:

    st.error(f"Connection error: {error}")

    st.info(
        "Check Docker, Google OAuth and Ollama, "
        "then restart the Streamlit application."
    )

    st.stop()


# ==========================================
# EMAIL INPUT FORM
# ==========================================

st.subheader("Compose a new email")

with st.form("email_form"):

    recipient = st.text_input(
        "Recipient email",
        value=st.session_state.recipient,
        placeholder="recipient@gmail.com",
    )

    subject = st.text_input(
        "Email subject",
        value=st.session_state.subject,
        placeholder="Meeting Schedule",
    )

    purpose = st.text_area(
        "What should the email communicate?",
        value=st.session_state.purpose,
        placeholder="Write a polite email asking for a meeting tomorrow.",
        height=120,
    )

    generate_button = st.form_submit_button(
        "✨ Generate Email Draft",
        use_container_width=True,
    )


if generate_button:

    if not valid_email(recipient):

        st.error("Please enter a valid email address.")

    elif not subject.strip():

        st.error("Email subject cannot be empty.")

    elif not purpose.strip():

        st.error("Please describe the purpose of the email.")

    else:

        try:

            with st.spinner("Qwen is generating your email..."):

                body = bridge.run(
                    bridge.generate(
                        subject,
                        recipient,
                        purpose,
                    ),
                    timeout=150,
                )

            st.session_state.recipient = recipient
            st.session_state.subject = subject
            st.session_state.purpose = purpose
            st.session_state.draft_body = body
            st.session_state.body_editor = body
            st.session_state.email_sent = False
            st.session_state.send_result = ""

            st.success("Email draft generated!")

        except Exception as error:

            st.error(f"Draft generation failed: {error}")


# ==========================================
# DRAFT EDITING AND REGENERATION
# ==========================================

if st.session_state.draft_body:

    st.divider()

    st.subheader("📄 Email Preview")

    st.write("**To:**", st.session_state.recipient)
    st.write("**Subject:**", st.session_state.subject)

    # Regenerate draft
    with st.expander("🔄 Improve or regenerate draft"):

        improvement = st.text_input(
            "How should I improve the email?",
            placeholder="Make it shorter and more professional.",
        )

        if st.button("Regenerate with AI"):

            if not improvement.strip():

                st.warning("Enter improvement instructions.")

            else:

                current_body = st.session_state.get(
                    "body_editor",
                    st.session_state.draft_body,
                )

                updated_purpose = f"""
Original instructions:
{st.session_state.purpose}

Current draft:
{current_body}

Additional improvement instructions:
{improvement}

Create an improved version.
Do not invent facts, dates or meeting times.
Return only the email body.
"""

                try:

                    with st.spinner("Regenerating draft..."):

                        new_body = bridge.run(
                            bridge.generate(
                                st.session_state.subject,
                                st.session_state.recipient,
                                updated_purpose,
                            ),
                            timeout=150,
                        )

                    st.session_state.draft_body = new_body
                    st.session_state.body_editor = new_body
                    st.session_state.email_sent = False
                    st.session_state.send_result = ""

                    st.success("Draft regenerated!")

                    st.rerun()

                except Exception as error:

                    st.error(f"Regeneration failed: {error}")

    # Editable email body
    st.write("**Edit your email body:**")

    edited_body = st.text_area(
        "Email body",
        key="body_editor",
        height=250,
        label_visibility="collapsed",
    )

    # Update draft state
    st.session_state.draft_body = edited_body

    st.divider()

    # ======================================
    # APPROVAL AND SENDING
    # ======================================

    st.subheader("📤 Send Email")

    if st.session_state.email_sent:

        st.success(st.session_state.send_result)

    else:

        approved = st.checkbox(
            "I have reviewed the recipient, subject and email body "
            "and approve sending this email."
        )

        if st.button(
            "Send Email",
            type="primary",
            use_container_width=True,
            disabled=(
                not approved
                or not edited_body.strip()
            ),
        ):

            try:

                with st.spinner("Sending email through MCP..."):

                    result = bridge.run(
                        bridge.send_email(
                            st.session_state.recipient,
                            st.session_state.subject,
                            edited_body,
                        ),
                        timeout=90,
                    )

                # Check the MCP response for an explicit success result.
                result_text = str(result)

                if "successfully sent" in result_text.lower():

                    st.session_state.email_sent = True

                    st.session_state.send_result = (
                        "Email successfully sent to "
                        + st.session_state.recipient
                    )

                    st.success(st.session_state.send_result)

                else:

                    st.error(
                        "MCP did not confirm successful sending. "
                        "Check the result and Gmail before retrying."
                    )

                    st.code(result_text)

            except Exception as error:

                st.error(
                    "Sending failed or timed out. "
                    "Check Gmail and MCP logs before retrying."
                )

                st.code(str(error))


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "AI Email Assistant | Qwen2.5 3B + LangChain + Ollama + MCP"
)
