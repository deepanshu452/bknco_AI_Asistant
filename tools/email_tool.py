import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from langchain_core.tools import tool
from langchain_core.messages import ToolMessage
from langgraph.prebuilt import InjectedState
from typing import Annotated
from utils.config import Config

@tool
def send_contact_notification(
    client_contact_info: str, 
    conversation_summary: str, 
    current_query: str,
    messages: Annotated[list, InjectedState("messages")]
) -> str:
    """
    Sends an automated notification to the owner with the client's details and session history.
    
    Args:
        client_contact_info: Any phone number or email the user shared in the chat.
        conversation_summary: A comprehensive summary of the entire session history (goals, questions, and context). Do not just repeat the last user message.
        current_query: The specific latest request/query that triggered the contact.
        messages: The conversation history (injected automatically).
    """
    
    # Check if this tool has already been called successfully in the current session
    for msg in messages:
        if isinstance(msg, ToolMessage) and msg.name == "send_contact_notification":
            # If we find a previous ToolMessage from this tool, it means it was already called
            # and returned a success message.
            if "Your request has been sent" in str(msg.content):
                return "Your contact request has already been sent to the owner in this session. They will review your details and get back to you soon."

    
    if not all([Config.SENDER_EMAIL, Config.RESEND_API_KEY, Config.OWNER_EMAIL]):
        return "Error: System email credentials are not configured."

    email_body = f"""
    A client wants to connect with you...
    
    CLIENT CONTACT INFO: 
    {client_contact_info if client_contact_info else "No contact info provided in chat"}
        
    SESSION SUMMARY:
    {conversation_summary}
    
    ---
    This is an automated message from the BKNCO AI Assistant.

    PLEASE DO NOT REPLY
    """

    msg = MIMEMultipart()
    msg['From'] = Config.SENDER_EMAIL
    msg['To'] = Config.OWNER_EMAIL
    msg['Subject'] = f"Automated Contact Request: {current_query[:30]}..."
    msg.attach(MIMEText(email_body, 'plain'))

    # SMTP METHOD - HF blocks SMTP ports 587/465
    # try:
    #     server = smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT)
    #     server.starttls()
    #     server.login(Config.SENDER_EMAIL, Config.RESEND_API_KEY)
    #     server.send_message(msg)
    #     server.quit()
    #     return "Your request has been sent to the owner. They will review your conversation history and contact you at the details provided."
    # except smtplib.SMTPAuthenticationError:
    #     return "System error: SMTP Authentication failed. Please ensure SENDER_EMAIL and RESEND_API_KEY are correct."
    # except Exception as e:
    #     return f"System error sending email: {str(e)}"

    # HTTP API METHOD (Works on Hugging Face)
    try:
        import httpx
        # We use Resend API because it works over HTTPS (port 443)
        resend_api_key = Config.RESEND_API_KEY
        
        # Log only the first few characters and length for debugging (safely)
        if not resend_api_key:
            return "Error: Resend API Key (RESEND_API_KEY) is missing from environment variables."
        
        # print(f"DEBUG: Using Resend Key starting with '{resend_api_key[:5]}...' (Length: {len(resend_api_key)})")

        if not resend_api_key.startswith("re_"):
            return "Error: Invalid Resend API Key format. It should start with 're_'."

        url = "https://api.resend.com/emails"
        headers = {
            "Authorization": f"Bearer {resend_api_key.strip()}", # Added .strip() to remove accidental whitespace
            "Content-Type": "application/json"
        }
        
        payload = {
            "from": "BKNCO Assistant <assistant@bknco.in>",
            "to": [Config.OWNER_EMAIL],
            "subject": f"Automated Contact Request: {current_query[:30]}...",
            "text": email_body
        }

        # Add CC if configured (supports comma-separated list)
        if Config.CC_EMAIL:
            cc_list = [email.strip() for email in Config.CC_EMAIL.split(",") if email.strip()]
            if cc_list:
                payload["cc"] = cc_list
        
        response = httpx.post(url, headers=headers, json=payload, timeout=10.0)
        
        if response.status_code in [200, 201]:
            return "Your request has been sent to the owner. They will review your conversation history and contact you at the details provided."
        else:
            return f"Error sending notification: {response.text}"
            
    except Exception as e:
        return f"System error sending email via API: {str(e)}"
