from flask_mail import Message
from flask import current_app

def send_email(subject, recipients, text_body, html_body=None):
    msg = Message(subject, sender=current_app.config['ADMINS'][0], recipients=recipients)
    msg.body = text_body
    if html_body:
        msg.html = html_body
    current_app.extensions['mail'].send(msg) 