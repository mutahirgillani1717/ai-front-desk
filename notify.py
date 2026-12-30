"""The bell: alerts your phone, email and n8n when a new lead arrives."""
import os
import smtplib
import time
from email.message import EmailMessage

import requests


def send_alert(lead):
    topic = os.getenv("NTFY_TOPIC", "").strip()
    webhook = os.getenv("N8N_WEBHOOK", "").strip()

    if topic:
        # Only the name goes to the phone alert. Full details stay in the dashboard.
        _post("ntfy", "https://ntfy.sh/", {
            "topic": topic,
            "title": "New website lead",
            "message": f"{lead['name']} wants to be contacted. Open the dashboard.",
            "priority": 5,
        })
    _email(lead)
    if webhook:
        _post("n8n", webhook, lead)


def _post(label, url, data):
    for attempt in (1, 2, 3):              # weak connections often work on a retry
        try:
            requests.post(url, json=data, timeout=10).raise_for_status()
            print(f"{label}: alert sent")
            return
        except requests.RequestException as error:
            print(f"{label}: try {attempt} failed:", error)
            time.sleep(2)


def _email(lead):
    """Sends the alert from your Gmail to yourself (skipped if not set up)."""
    user = os.getenv("GMAIL_USER", "").strip()
    password = os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "")
    if not (user and password):
        return
    mail = EmailMessage()
    mail["Subject"] = "New website lead"
    mail["From"] = mail["To"] = user
    mail.set_content(f"{lead['name']} wants to be contacted. Open the dashboard.")
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as server:
            server.login(user, password)
            server.send_message(mail)
        print("email: alert sent")
    except (smtplib.SMTPException, OSError) as error:
        print("email: failed:", error)