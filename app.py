import imaplib
import smtplib
import email
import time
import schedule

from email.mime.text import MIMEText
from email.header import decode_header

from config import *
from classifier import get_reply


# ----------------------------
# LAST UID FUNCTIONS
# ----------------------------

def get_last_uid():
    try:
        with open("last_uid.txt", "r") as f:
            return int(f.read().strip())
    except:
        return 0


def save_last_uid(uid):
    with open("last_uid.txt", "w") as f:
        f.write(str(uid))


# ----------------------------
# CONNECT TO GMAIL
# ----------------------------

def connect_imap():
    mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
    mail.login(EMAIL_ADDRESS, APP_PASSWORD)
    return mail


# ----------------------------
# SEND EMAIL
# ----------------------------

def send_reply(receiver, subject, body):

    msg = MIMEText(body)

    msg["From"] = EMAIL_ADDRESS
    msg["To"] = receiver
    msg["Subject"] = "Re: " + subject

    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

    server.starttls()

    server.login(EMAIL_ADDRESS, APP_PASSWORD)

    server.sendmail(
        EMAIL_ADDRESS,
        receiver,
        msg.as_string()
    )

    server.quit()


# ----------------------------
# GET BODY
# ----------------------------

def get_email_body(message):

    if message.is_multipart():

        for part in message.walk():

            content_type = part.get_content_type()

            disposition = str(part.get("Content-Disposition"))

            if content_type == "text/plain" and "attachment" not in disposition:

                return part.get_payload(decode=True).decode(errors="ignore")

    else:

        return message.get_payload(decode=True).decode(errors="ignore")

    return ""


# ----------------------------
# FIRST RUN
# ----------------------------

def initialize():

    last_uid = get_last_uid()

    if last_uid != 0:
        return

    print("Initializing...")

    mail = connect_imap()

    mail.select("INBOX")

    status, data = mail.uid("search", None, "ALL")

    if status == "OK":

        uids = data[0].split()

        if uids:
            latest_uid = int(uids[-1])
            save_last_uid(latest_uid)
            print("Old emails ignored.")

    mail.logout()


# ----------------------------
# CHECK EMAILS
# ----------------------------

def check_emails():

    print("Checking for new emails...")

    mail = connect_imap()

    mail.select("INBOX")

    last_uid = get_last_uid()

    status, data = mail.uid("search", None, "ALL")
    print("Status:", status)
    print("All UIDs:", data)

    if status != "OK":
        mail.logout()
        return

    uids = data[0].split()
    print("UID List:", uids)
    print("Last UID in file:", last_uid)

    for uid in uids:

        uid = int(uid)

        if uid <= last_uid:
            continue

        status, msg_data = mail.uid("fetch", str(uid), "(RFC822)")

        if status != "OK":
            continue

        raw_email = msg_data[0][1]

        message = email.message_from_bytes(raw_email)

        sender = email.utils.parseaddr(message["From"])[1]

        # Ignore your own emails
        if sender.lower() == EMAIL_ADDRESS.lower():
            save_last_uid(uid)
            continue

        # Ignore no-reply emails
        if "noreply" in sender.lower() or "no-reply" in sender.lower():
            save_last_uid(uid)
            continue

        subject = message["Subject"] or ""

        decoded = decode_header(subject)[0]

        if isinstance(decoded[0], bytes):
            subject = decoded[0].decode(
                decoded[1] if decoded[1] else "utf-8",
                errors="ignore"
            )

        body = get_email_body(message)

        print("--------------------------------")
        print("NEW EMAIL")
        print("From :", sender)
        print("Subject :", subject)
        print("--------------------------------")

        reply = get_reply(subject + " " + body)

        send_reply(sender, subject, reply)

        print("Reply Sent Successfully")

        save_last_uid(uid)

    mail.logout()


# ----------------------------
# START PROGRAM
# ----------------------------

initialize()

print("===================================")
print("SMART EMAIL AUTO REPLY STARTED")
print("===================================")

check_emails()

schedule.every(CHECK_INTERVAL).seconds.do(check_emails)

while True:

    schedule.run_pending()

    time.sleep(1)