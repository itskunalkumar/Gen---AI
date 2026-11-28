from fastmcp import FastMCP, Client
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv
load_dotenv()

mcp = FastMCP(
    name="Send Email"
)

sender_email = os.getenv("GMAIL_ADDRESS")
password=os.getenv("GMAIL_APP_PASSWORD")


def _send(email: str, subject: str, body: str) -> str:

    if not sender_email or not password:
        raise ValueError("Gmail credentials are missing")

    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = email
    message["Subject"] = subject

    message.attach(MIMEText(body, "plain"))

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as server:
        server.starttls()
        server.login(sender_email, password)
        server.sendmail(sender_email, email, message.as_string())

    return f"Email successfully sent to {email}"

@mcp.tool
def send_email(email:str, subject:str, body:str) ->str:
    """
    Can send email to any email address, just required Email Address, Subject and Body.
    Args:
    email - email address,
    subject - one line subject of email,
    body - complete formatted plan email body
    """
    return _send (email, subject, body)

if __name__ == "__main__":
    mcp.run(transport="streamable-http")