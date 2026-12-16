from fastapi import APIRouter, Depends,status, Request
from sqlalchemy.orm import Session
from src.users import controllers
from src.users.dtos import LoginSchema, UserSchema,UserResponseSchema
from src.utils.db import get_db

user_routes = APIRouter(prefix="/user")


@user_routes.post("/register",status_code=status.HTTP_201_CREATED)
async def register(body: UserSchema, db: Session = Depends(get_db)):
    return await controllers.register(body, db)

@user_routes.post("/login",status_code=status.HTTP_200_OK)
def login(body:LoginSchema,db:Session=Depends(get_db)):
    return controllers.login_user(body,db)


@user_routes.get("/is_auth", status_code=status.HTTP_200_OK, response_model=UserResponseSchema)
def is_auth(request: Request, db: Session = Depends(get_db)):
    return controllers.is_authenticated(request,db)
