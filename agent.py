import imaplib
import email
from email.header import decode_header
from google import genai
import time
import os 
from dotenv import load_dotenv
load_dotenv()


EMAIL_ACCOUNT = os.getenv('EMAIL_ACCOUNT')
APP_PASSWORD = os.getenv('APP_PASSWORD')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# Configure the AI Brain
client=genai.Client(api_key=GEMINI_API_KEY)

def classify_email_with_ai(subject):
    prompt = f"""
    You are my smart email assistant. Read this email subject line: "{subject}"
    
    Categorize it into exactly ONE of these three labels:
    1. SOCIAL - (Logins, Instagram alerts, Facebook, friend requests)
    2. PROMO - (Sales, newsletters, marketing, discounts)
    3. IMPORTANT - (Real people, work, receipts, flight tickets)
    
    Reply ONLY with the label name (SOCIAL, PROMO, or IMPORTANT). No other text.
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        return f"Error: {str(e)}"

def fetch_and_classify_emails():
    print("Connecting to Gmail IMAP Server...\n")
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    
    try:
        mail.login(EMAIL_ACCOUNT, APP_PASSWORD)
        mail.select("INBOX")
        status, messages = mail.search(None,"ALL" )
        print(messages)
        email_ids = messages[0].split()
        
        print("AI Agent is reading and classifying your last 10 emails...\n")
        print("-" * 50)
        
        for e_id in email_ids[-10:]:
            status, msg_data = mail.fetch(e_id, "(RFC822)")
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding if encoding else "utf-8")
                    
                    # Send to LLM
                    ai_decision = classify_email_with_ai(subject)
                    
                    print(f"Subject: {subject}")
                    print(f"AI Decision: [{ai_decision}]")
                    
                    #action
                    if "SOCIAL" in ai_decision or "PROMO" in ai_decision:
                        print("Deleting email...")
                        mail.store(e_id, '+X-GM-LABELS', '\\Trash')
                        mail.store(e_id,"+FLAGS", "\\Deleted")
                    else:
                        print("Action: Do nothing")
                    
                    print("-" * 50)

                    time.sleep(8)
                    
        mail.expunge()
        print("\nInbox cleanup complete! Junk emails moved to the Trash.")
                    
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        mail.close()
        mail.logout()
        print("\nDisconnected from Gmail.")

if __name__ == "__main__":
    fetch_and_classify_emails()