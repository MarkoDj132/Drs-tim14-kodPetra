# Slanje imejla ne blokira HTTP zahtev: poruka ide u Redis red, a šalje je zaseban proces
# (workers/email_worker.py).  Upotreba:  send_email("a@b.rs", "Naslov", "Tekst")
import json

from app.extensions import redis_client

EMAIL_QUEUE = "email_queue"


def send_email(to, subject, body):
    try:
        redis_client.rpush(EMAIL_QUEUE, json.dumps({"to": to, "subject": subject, "body": body}))
    except Exception as e:  # imejl ne sme da obori zahtev
        print("Imejl nije stavljen u red:", e)
