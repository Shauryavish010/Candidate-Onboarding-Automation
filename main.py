import mysql.connector
import smtplib
from email.message import EmailMessage
from config import DB_CONFIG, EMAIL_CONFIG
from datetime import datetime


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def send_email(to_email, subject, body):
    msg = EmailMessage()
    msg["From"] = EMAIL_CONFIG["sender_email"]
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(
            EMAIL_CONFIG["sender_email"],
            EMAIL_CONFIG["sender_password"]
        )
        server.send_message(msg)


def add_candidate(name, email, status):
    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO candidates (name, email, status) VALUES (%s, %s, %s)",
        (name, email, status)
    )
    db.commit()


    if status.lower() == "applied":
        send_email(
            email,
            "Application Received",
            f"Hello {name},\n\nYour application has been received."
        )

    elif status.lower() == "selected":
        send_email(
            email,
            "Congratulations!",
            f"Hello {name},\n\nYou have been selected. HR will contact you."
        )

    log_action(name, status)

    cursor.close()
    db.close()


def log_action(name, status):
    with open("logs.txt", "a") as file:
        file.write(f"{datetime.now()} - {name} - {status}\n")


if __name__ == "__main__":
    name = input("Enter candidate name: ")
    email = input("Enter candidate email: ")
    status = input("Enter status (Applied/Selected): ")

    add_candidate(name, email, status)

