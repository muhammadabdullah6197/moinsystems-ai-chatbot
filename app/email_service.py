import smtplib
from email.message import EmailMessage
from app.config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, LEAD_EMAIL_TO

def send_lead_email(lead_data: dict) -> bool:
    body = (
        "New Website Chatbot Lead — MoinSystems AI\n\n"
        f"Name: {lead_data.get('full_name')}\n"
        f"Email: {lead_data.get('email')}\n"
        f"Phone: {lead_data.get('contact_number')}\n"
        f"Project Summary: {lead_data.get('project_summary') or 'N/A'}\n"
    )

    if not SMTP_USER or not SMTP_PASSWORD:
        print("\n=== [SIMULATED EMAIL SENT] ===")
        print(f"To: {LEAD_EMAIL_TO}\n{body}")
        print("==============================\n")
        return True

    try:
        msg = EmailMessage()
        msg["Subject"] = "New Website Chatbot Lead — MoinSystems AI"
        msg["From"] = SMTP_USER
        msg["To"] = LEAD_EMAIL_TO
        msg.set_content(body)

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Email delivery error: {e}")
        return False