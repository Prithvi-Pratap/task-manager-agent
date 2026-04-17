# Task Manager Agent


A task manager agent that reads your emails and categorised based on important task, spam, promotional mails. After categorisation it will either move them to spam, or delete promotional mail, or DM you the important task on telegram with Deadlines and other meta data.

## Setup

**1. Clone and install dependencies**
```bash
pip install -r requirements.txt
```

**2. Add your API key**

Get an app password from the google account

Create a telegram bot, and get the token

create a `.env` file in the root:
```
EMAIL_ACCOUNT="abcd@gmail.com"

APP_PASSWORD=""

GEMINI_API_KEY=""

TELEGRAM_BOT_TOKEN=""

TELEGRAM_CHAT_ID=""

**3. Run the app**
```bash
python ./app.py
```