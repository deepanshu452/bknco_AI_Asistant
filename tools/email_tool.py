import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from langchain_core.tools import tool
from utils.config import Config

@tool
def send_contact_notification(client_contact_info: str, conversation_summary: str, current_query: str) -> str:
    """
    Sends an automated notification to the owner with the client's details and session history.
    
    Args:
        client_contact_info: Any phone number or email the user shared in the chat.
        conversation_summary: A brief summary of what the user has been asking about in this session.
        current_query: The specific latest request/query that triggered the contact.
    """
    
    if not all([Config.SENDER_EMAIL, Config.SENDER_PASSWORD, Config.OWNER_EMAIL]):
        return "Error: System email credentials are not configured."

    email_body = f"""
    SYSTEM NOTIFICATION: A client wants to connect with you
    
    CLIENT CONTACT INFO: 
    {client_contact_info if client_contact_info else "No contact info provided in chat"}
        
    SESSION SUMMARY:
    {conversation_summary}
    
    ---
    This is an automated message from the BKNCO AI Assistant.
    """

    msg = MIMEMultipart()
    msg['From'] = Config.SENDER_EMAIL
    msg['To'] = Config.OWNER_EMAIL
    msg['Subject'] = f"Automated Contact Request: {current_query[:30]}..."
    msg.attach(MIMEText(email_body, 'plain'))

    try:
        server = smtplib.SMTP(Config.SMTP_SERVER, Config.SMTP_PORT)
        server.starttls()
        server.login(Config.SENDER_EMAIL, Config.SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        return "Your request has been sent to the owner. They will review your conversation history and contact you at the details provided."
    except smtplib.SMTPAuthenticationError:
        return "System error: SMTP Authentication failed. Please ensure SENDER_EMAIL and SENDER_PASSWORD are correct. If using Gmail, you MUST use an 'App Password', not your regular account password."
    except Exception as e:
        return f"System error sending email: {str(e)}"
