from fastapi import FastAPI
from starlette.responses import JSONResponse
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from pydantic import EmailStr, BaseModel
from typing import List




conf = ConnectionConfig(
    MAIL_USERNAME = "kollurisanthoshkumar30k@gmail.com",
    MAIL_PASSWORD = "ajqo rkpr rwby lrwn",
    MAIL_FROM = "kollurisanthoshkumar30k@gmail.com",
    MAIL_PORT = 587,
    MAIL_SERVER = "smtp.gmail.com",
    MAIL_FROM_NAME="santhosh_Tech_FastApi",
    MAIL_STARTTLS = True,
    MAIL_SSL_TLS = False,
    USE_CREDENTIALS = True,
    VALIDATE_CERTS = True
)






async def send_email(emails: List[str]) -> dict:
    html = """<p>Hi this test mail, thanks for using Fastapi-mail</p> """

    message = MessageSchema(
        subject="Fastapi-Mail module",
        recipients=emails,
        body=html,
        subtype=MessageType.html)

    fm = FastMail(conf)
    await fm.send_message(message)
    return {"message": "mail sent Successfully"}