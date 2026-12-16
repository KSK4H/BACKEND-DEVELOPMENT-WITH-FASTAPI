from fastapi import Request,HTTPException,status,Depends
from src.utils import settings
from sqlalchemy.orm import Session
from src.users.models import UserModel
from src.utils.db import get_db
import jwt
from datetime import datetime, timedelta, timezone

def is_authenticated(request: Request, db: Session=Depends(get_db)):
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are unauthorized",
        )

    token = auth_header.strip().split(" ")[-1]
    print(token,"tok")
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

    print("data",data)

    user_id = data.get("_id")
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="You are unauthorized",
        )

    return user