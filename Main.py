import imaplib
import email
import time
import requests
import re

IMAP_SERVER = "imap.mail.me.com"
EMAIL = "bryanvanrooij@icloud.com"
PASSWORD = "kwqd-kule-xjbq-vrgx"
DISCORD_WEBHOOK = "jouw-discord-webhook-url"
CHECK_INTERVAL = 300

def get_text_from_email(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                return part.get_payload(decode=True).decode()
    else:
        return msg.get_payload(decode=True).decode()
    return ""

def parse_info(text):
    order = re.search(r'Order ID[:\s]+(\d+)', text)
    event = re.search(r'Event[:\s]+(.+)', text)
    tickets = re.search(r'Number of Tickets[:\s]+(\d+)', text)
    price = re.search(r'Total Proceeds[:\s]+(€[\d.]+)', text)
    return {
        "order": order.group(1) if order else "?",
        "event": event.group(1).strip() if event else "?",
        "tickets": tickets.group(1) if tickets else "?",
        "total": price.group(1) if price else "?"
    }

def send_discord(info):
    msg = f"🎟️ **Nieuwe Viagogo Sale!**\n📋 Order: {info['order']}\n🎵 Event: {info['event']}\n🎫 Tickets: {info['tickets']}\n💶 Totaal: {info['total']}"
    requests.post(DISCORD_WEBHOOK, json={"content": msg})

def check_mail():
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL, PASSWORD)
    mail.select("Viagogo Good")
    _, msgs = mail.search(None, 'UNSEEN SUBJECT "Congratulations your tickets have sold"')
    for num in msgs[0].split():
        _, data = mail.fetch(num, "(RFC822)")
        msg = email.message_from_bytes(data[0][1])
        text = get_text_from_email(msg)
        info = parse_info(text)
        send_discord(info)
    mail.logout()

while True:
    try:
        check_mail()
    except Exception as e:
        print(f"Error: {e}")
    time.sleep(CHECK_INTERVAL)
