import imaplib
import email
from email.header import decode_header
from google import genai
import time
import json
import requests
import os
from dotenv import load_dotenv


load_dotenv()

EMAIL_ACCOUNT = os.getenv('EMAIL_ACCOUNT')
APP_PASSWORD = os.getenv('APP_PASSWORD')
# GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')

# Initialize the AI Brain
# client = genai.Client(api_key=GEMINI_API_KEY)

# --- TOOL 1: TELEGRAM ----
def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": text, "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload)
        print("📲 ACTION: Telegram message sent successfully!")
    except Exception as e:
        print(f"Failed to send Telegram message: {e}")

# --- HELPER: READ EMAIL BODY ---
def get_email_body(msg):

    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                try:
                    return part.get_payload(decode=True).decode()
                except:
                    pass
    else:
        return msg.get_payload(decode=True).decode()
    return "No readable text found."

# --- THE BRAIN ---
# def analyze_email_with_ai(subject, body):
    # We truncate the body to 1500 characters so we don't overwhelm the AI with huge email trails
    truncated_body = body[:1500] 
    
    prompt = f"""
    You are an elite autonomous executive assistant.
    Read the following email:
    SUBJECT: {subject}
    BODY: {truncated_body}
    
    Decide what to do with this email. You have three choices:
    1. "TRASH" - If it is promotional, marketing, spam, or a social media alert.
    2. "TASK" - If it contains actionable items, training modules, deadlines, or important requests.
    3. "IGNORE" - If it's a normal conversation that doesn't fit the above two.
    
    If the decision is "TASK", create a clean, bulleted to-do list extracted from the email.
    
    Respond ONLY with a valid JSON object in this exact format, with no markdown formatting or backticks:
    {{
        "decision": "TRASH",
        "tasks": "Extracted tasks go here, or leave blank if none."
    }}
    """
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt
        )
        # Clean the response in case the AI added markdown blocks
        clean_text = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(clean_text)
    except Exception as e:
        print(f"AI Error: {e}")
        return {"decision": "ERROR", "tasks": ""}

def analyze_email_with_ai(subject, body):
    # Truncate to save processing power on your local machine
    truncated_body = body[:1500] 
    
    prompt = f"""
    You are an elite autonomous executive assistant.
    Read the following email:
    SUBJECT: {subject}
    BODY: {truncated_body}
    
    Decide what to do with this email. You have three choices:
    1. "TRASH" - If it is promotional, marketing, spam, or a social media notification.
    2. "TASK" - If it contains actionable items, training modules, deadlines, or important requests.
    3. "IGNORE" - If it's a normal conversation that doesn't fit the above two.
    
    If the decision is "TASK", create a clean, bulleted to-do list extracted from the email.
    
    Respond ONLY with a valid JSON object in this exact format:
    {{  
        "decision": "TRASH",
        "tasks": "Extracted tasks go here, or leave blank if none.",
        "date of message received": "date of message",
        "deadline": "deadline date, or leave blank if none.",
        "sender": "sender",
        
    }}
    """
    
    # ollama endpoint
    url = "http://localhost:11434/api/generate"
    
    payload = {
        "model": "llama3",
        "prompt": prompt,
        "stream": False,
        "format": "json" 
    }
    
    try:
        response = requests.post(url, json=payload)
        data = response.json()
        
        clean_json = json.loads(data['response'])
        return clean_json
        
    except Exception as e:
        print(f"Ollama Error (Make sure Ollama app is running!): {e}")
        return {"decision": "ERROR", "tasks": ""}

# --- THE AGENT LOOP ---
def run_agent():
    print("Connecting to Gmail...\n")
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    
    try:
        mail.login(EMAIL_ACCOUNT, APP_PASSWORD)
        mail.select("INBOX")
        status, messages = mail.search(None, "UNSEEN")
        email_ids = messages[0].split()
        
        print(f"🤖 Agent activated. Found {len(email_ids)} unread emails. Processing the last 5...\n")
        print("-" * 50)
        
        for e_id in email_ids[-5:]:
            status, msg_data = mail.fetch(e_id, "(RFC822)")
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # 1. Observation (Extract Subject and Body)
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding if encoding else "utf-8")
                    
                    body = get_email_body(msg)
                    
                    print(f"📧 Analyzing: {subject}")
                    

                    ai_response = analyze_email_with_ai(subject, body)
                    decision = ai_response.get("decision", "ERROR")
                    tasks = ai_response.get("tasks", "")
                    
                    print(f"🧠 Decision: [{decision}]")
                    

                    if decision == "TRASH":
                        print("🗑️ ACTION: Using Trash Tool.")
                        mail.store(e_id, '+X-GM-LABELS', '\\Trash')
                        mail.store(e_id, '+FLAGS', '\\Deleted')
                        
                    elif decision == "TASK":
                        print("📝 ACTION: Using Telegram Tool.")
                        alert_message = f"🚨 *New Task Alert!*\n*From:* {subject}\n\n*To-Do:*\n{tasks}"
                        send_telegram_message(alert_message)
                        # Optionally mark as read so it doesn't process again
                        mail.store(e_id, '+FLAGS', '\\Seen')
                        
                    else:
                        print("✅ ACTION: Ignored (Left in Inbox).")
                        
                    print("-" * 50)
                    time.sleep(8) # Rate limit protection
        
        mail.expunge()
        print("\n✨ Agent cycle complete!")
                    
    except Exception as e:
        print(f"An critical error occurred: {e}")
    finally:
        mail.logout()

if __name__ == "__main__":
    run_agent()