from dotenv import load_dotenv
load_dotenv(override=True)
from fastapi.security import HTTPAuthorizationCredentials,HTTPBearer
from fastapi import Depends,HTTPException
from database.database import *
from database.schemas import *
from sqlalchemy.orm import Session
from jose import JWTError,jwt
import os
from datetime import timedelta,datetime


SECREAT_KEY = os.getenv("SECREAT_KEY")
ALGORITHM = os.getenv("ALGORITHM")



security = HTTPBearer()


def create_token(username : str,token_type:str,exp_time:timedelta):
    payload = {"username":username,"type":token_type,"exp":exp_time + datetime.utcnow()}
    return jwt.encode(payload,SECREAT_KEY,algorithm=ALGORITHM)


def authenticate_curr_user(credentials: HTTPAuthorizationCredentials = Depends(security) ,db : Session = Depends(get_db)):
    try:
        payload = jwt.decode(credentials.credentials,SECREAT_KEY,algorithms=[ALGORITHM])

        if payload.get("type") != "access":
            raise HTTPException(detail="Invalid token type or token expired",status_code=401)

        user = db.query(UserDB).filter(UserDB.username == payload.get("username")).first()

        if not user:
            raise HTTPException("Invaild User",status_code=401)
        return user
    


    except JWTError:
        raise HTTPException(detail="Authentication problem..!!",status_code=500)
    

def authenticate_admin(current_user : UserDB = Depends(authenticate_curr_user)):
    if not current_user.is_admin:
        raise HTTPException(detail="You are unauthorized to move forward here",status_code=403)
    return current_user 