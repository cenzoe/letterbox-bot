# 📮 Letter Box Bot

An anonymous messaging bot for Telegram. Each user gets their own personal link, and messages sent through that link are delivered to them **anonymously**.

## Features

* A unique, unpredictable personal link (`ref_code`) for every user
* Anonymous messaging flow using Telegram deep links (`/start <ref_code>`)
* The sender's Telegram ID and username are never shown to the recipient (messages are sent as new messages rather than forwarded)
* Currently supports **text messages only**
* State management using Aiogram FSM (`waiting_for_message`)
* SQLite database using built-in `sqlite3` with no ORM
* Prevents users from sending anonymous messages to themselves
* Simple anti-spam cooldown (default: 3 seconds)
* Handles cases where the recipient has blocked the bot without crashing (`TelegramForbiddenError`)

## Project Structure

```text
letter-box/
│
├── main.py          # Bot entry point
├── database.py      # SQLite database operations
├── handlers.py      # Handlers and FSM logic
├── keyboards.py     # Inline keyboards
├── config.py        # Configuration loaded from .env
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation

```bash
git clone <repo-url>
cd letter-box
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Configure `.env`

Copy the `.env.example` file:

```bash
cp .env.example .env
```

Open `.env` and replace `BOT_TOKEN` with the token obtained from [@BotFather](https://t.me/BotFather):

```text
BOT_TOKEN=123456789:AAExampleTokenHere
DB_PATH=letterbox.db
MESSAGE_COOLDOWN_SECONDS=3
```

The `.env` file is included in `.gitignore`, so your bot token will not be uploaded to GitHub.

## Run

```bash
python main.py
```

Once the bot is running, send `/start` to your bot on Telegram. Your personal link will be generated automatically.

## How It Works

1. User A sends `/start` → the bot generates a personal link such as `t.me/BOT_USERNAME?start=abc123`.
2. User A shares the link with User B.
3. User B opens the link → Telegram starts the bot with `/start abc123`, and the bot enters the "waiting for message" state using FSM.
4. User B sends a text message → the bot delivers it to User A anonymously, without revealing any sender information.
5. User A receives the message but cannot see who sent it.

## Note

This project is intentionally designed to be minimal. It does not use Docker, Redis, PostgreSQL, or additional frameworks.

For small and fast Telegram bots, **Aiogram 3.x + SQLite** is more than enough.
