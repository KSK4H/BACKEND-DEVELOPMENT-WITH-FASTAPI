from sqlalchemy.orm import Session
from src.users.dtos import UserSchema
from pwdlib import PasswordHash
from fastapi import HTTPException,status,Request
from src.users.models import UserModel
from src.users.dtos import LoginSchema
import jwt
from src.utils import settings
from datetime import datetime, timedelta, timezone
from src.utils.mail import send_email

password_hash = PasswordHash.recommended()

def get_password_hash(password):
    return password_hash.hash(password)

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)




async def register(body: UserSchema, db: Session):
    # 1. Filter for an existing user with the same username
    existing_username = (
        db.query(UserModel).filter(UserModel.username == body.username).first()
    )
    if existing_username:
        raise HTTPException(status_code=400, detail="Username already exists")

    # 2. Filter for an existing user with the same email
    existing_email = (
        db.query(UserModel).filter(UserModel.email == body.email).first()
    )
    if existing_email:
        raise HTTPException(status_code=400, detail="Email already exists")
    

    
    
    new_user = UserModel(
        name=body.name,
        username=body.username,
        email=body.email,
        hash_password=get_password_hash(body.password),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    ##send_email
    res=await send_email([new_user.email])

    return  {new_user}

def login_user(body: LoginSchema, db: Session):
    user = (
        db.query(UserModel).filter(UserModel.username == body.username).first()
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    if not verify_password(body.password, user.hash_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )
    exp_time = datetime.now(timezone.utc) + timedelta(
    minutes=settings.Settings().EXP
    )
    #jwt claims like exp,_id 
    token = jwt.encode(
        {"_id": user.id,"exp":exp_time}, settings.Settings().SECRET_KEY, settings.Settings().ALGORITHM
    )
    print(exp_time)
    return {"token": token,"user_id":user.id}


## TOKEN Send -
#epiration is detected automatically inside jwt.decode(...)
"""    def is_authenticated(request: Request, db: Session):
        token = request.headers.get("Authorization")
        token = token.split(" ")[-1]

        data = jwt.decode(token, settings.Settings().SECRET_KEY, settings.Settings().ALGORITHM)
        print(data)

        exp_time = data.get("exp")

        current_time = datetime.now().timestamp()
        if current_time > exp_time:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="You are unauthorized",
            )

        user_id = data.get("_id")
        user = db.query(UserModel).filter(UserModel.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="You are unauthorized",
            )

        return user"""


"""expiration is detected automatically inside jwt.decode(...)
from jwt.exceptions import InvalidTokenError


## TOKEN Send -
def is_authenticated(request: Request, db: Session):
    try:
        token = request.headers.get("authorization")
        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="You are unauthorized.",
            )

        token = token.split(" ")[-1]

        cfg = settings.Settings()
        data = jwt.decode(token, cfg.SECRET_KEY, algorithms=[cfg.ALGORITHM])
        user_id = data.get("_id")

        user = db.query(UserModel).filter(UserModel.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="You are unauthorized.",
            )

        return user
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are unauthorized.",
        )"""
def is_authenticated(request: Request, db: Session):
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are unauthorized",
        )

    token = auth_header.strip().split(" ")[-1]
    cfg = settings.Settings()

    try:
        data = jwt.decode(token, cfg.SECRET_KEY, algorithms=[cfg.ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are unauthorized",
        )

    print(data)

    user_id = data.get("_id")
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are unauthorized",
        )

    return user