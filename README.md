# AI Front Desk
A website assistant that answers questions, remembers the chat, collects leads,
alerts your phone and shows everything in a private dashboard.

## Start
Double-click `start.bat`.
- Chat: http://127.0.0.1:8000
- Dashboard: http://127.0.0.1:8000/admin (username `admin`, password in `.env`)

## Phone alerts
1. Install the free **ntfy** app on your phone.
2. Make up a long random topic, e.g. `st-leads-` followed by random letters.
3. Subscribe to it in the app, and put the same text after `NTFY_TOPIC=` in `.env`.
4. Close the server window and start it again (needed after any `.env` change).

## What each file does
| File | Job | What you can edit |
|---|---|---|
| `main.py` | Receives messages, chooses form or AI, serves the pages | `RULES` (tone) |
| `leads.py` | Asks name, contact, need and time | `WANTS`, `QUESTIONS` |
| `db.py` | Saves chats and leads | Add a column |
| `notify.py` | Phone and n8n alerts | Alert text |
| `info.txt` | Company facts the AI reads | Keep it true and current |
| `index.html` | Chat window | Colours, buttons |
| `admin.html` | Leads dashboard | Table columns |
| `widget.js` | Chat button for a website | Button text |
| `.env` | Password and settings | Always change the password |

## How one message travels
1. `index.html` sends the message with a visitor ID.
2. `leads.py` checks: does this person want to be contacted?
3. If yes, it asks the next question. If no, `main.py` asks the AI, with the last 8 messages.
4. A complete lead is saved by `db.py`, then `notify.py` rings your phone.

## Before putting it on a live website
It runs on your laptop only. Going live needs a server with HTTPS that can run the
AI model (or a paid AI service), a strong password, a limit on messages per visitor,
and a privacy policy that mentions saved chats.
