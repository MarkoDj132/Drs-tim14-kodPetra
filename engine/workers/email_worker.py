# Vlasnik: Član 1
# Zaseban proces za slanje imejlova: uzima poruke iz Redis reda "email_queue".
# Pokreće ga run.py, a može i samostalno:  python -m workers.email_worker
import json
import smtplib
import time
from email.message import EmailMessage

import redis

from app.config import Config

EMAIL_QUEUE = "email_queue"


def send(job):
    if not Config.SMTP_HOST:  # razvoj bez SMTP-a: samo ispiši poruku
        print("[email] Za: %s | Naslov: %s\n%s" % (job["to"], job["subject"], job["body"]), flush=True)
        return
    msg = EmailMessage()
    msg["From"] = Config.SMTP_FROM
    msg["To"] = job["to"]
    msg["Subject"] = job["subject"]
    msg.set_content(job["body"])
    with smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT, timeout=15) as server:
        server.starttls()
        if Config.SMTP_USER:
            server.login(Config.SMTP_USER, Config.SMTP_PASSWORD)
        server.send_message(msg)


def run():
    print("[email] worker pokrenut", flush=True)
    r = redis.Redis.from_url(Config.REDIS_URL, decode_responses=True)
    while True:
        try:
            item = r.blpop(EMAIL_QUEUE, timeout=5)
            if item is None:
                continue
            send(json.loads(item[1]))
        except redis.RedisError as e:
            print("[email] Redis nedostupan:", e, flush=True)
            time.sleep(5)
        except Exception as e:  # greška SMTP-a ne sme da zaustavi worker
            print("[email] greška pri slanju:", e, flush=True)


if __name__ == "__main__":
    run()
