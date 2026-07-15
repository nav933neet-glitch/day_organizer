from flask_mail import Mail, Message
import random
import os 
from dotenv import load_dotenv


mail = Mail()
load_dotenv()


def init_mail(app):
    app.config["MAIL_SERVER"] = "smtp.gmail.com"
    app.config["MAIL_PORT"] = 587
    app.config["MAIL_USE_TLS"] = True
    app.config["MAIL_USERNAME"] = os.getenv("MAIL_USERNAME")
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv("MAIL_DEFAULT_SENDER")
    app.config["MAIL_PASSWORD"] = os.getenv("MAIL_PASSWORD")
    mail.init_app(app)


def generate_otp():
    return str(random.randint(100000, 999999))


def send_otp(email, otp):
    try:
        msg = Message(subject="Your login OTP", sender=os.getenv("MAIL_USERNAME"), recipients=[email])
        msg.body = f"""Your OTP is: {otp}. 
                It is valid for for 5 minutes. 
                If you did not request this login, please ignore this email.
                """
        mail.send(msg)
        print("Mail sent seccussfully!")
    except Exception as e:
        print('Error:', e)
        

if __name__ == "__main__":
    otp = generate_otp()
    print("Generated OTP:", otp)
