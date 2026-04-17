import imaplib
import email
from email.header import decode_header
import os
from dotenv import load_dotenv

load_dotenv()

EMAIL_ACCOUNT=os.getenv('EMAIL_ACCOUNT')
APP_PASSWORD=os.getenv('APP_PASSWORD')

def fetch_unread_email():
    print("Connecting to Gmail IMAP server...")
    
    #Connect to gmail's IMAP sever
    mail=imaplib.IMAP4_SSL('imap.gmail.com')
    
    try:
        #log in and select inbox
        mail.login(EMAIL_ACCOUNT, APP_PASSWORD)
        mail.select("INBOX")
        
        status, messages= mail.search(None,"UNSEEN")
        
        # get the list of email ids
        email_ids=messages[0].split()
        print(f"found {len(email_ids)} unread emails.\n")
        
        for id in email_ids:
            status, msg_data=mail.fetch(id, "(RFC822)")
            
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    
                    #parse the raw email bytes into readable format
                    msg=email.message_from_bytes(response_part[1])
                    
                    subject, encoding=decode_header(msg["Subject"])[0]
                    
                    if isinstance(subject,bytes):
                        #decode if its in bytes
                        
                        subject=subject.decode(encoding if encoding else "utf-8")
                    
                    print(f"Subject: {subject}")
                    
                    #check for attachments
                    
    except Exception as e:
        print("An error occured:",e)
        
    finally:
        mail.close()
        mail.logout()
        print("Disconnected from Gmail.")
        

if __name__=="__main__":
    fetch_unread_email()