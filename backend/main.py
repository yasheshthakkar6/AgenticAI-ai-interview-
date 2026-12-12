from dotenv import load_dotenv
load_dotenv(override=True)
from fastapi import HTTPException,FastAPI,Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from jose import JWTError,jwt
from passlib.context import CryptContext
import os
from sqlalchemy.orm import Session
from database.database import *
from database.schemas import *
from auth.auth import *
from datetime import datetime,timedelta
from langgraph_functions.langgraph_exp import *
from langgraph.types import Command


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_headers=["*"],
    allow_methods=["*"],
    allow_origins=["http://localhost:5173","http://127.0.0.1:3000"]
)

pwt_context = CryptContext(
    schemes=["bcrypt"],
    deprecated = "auto"
)


ALGORITHM = os.getenv("ALGORITHM")
SECREAT_KEY = os.getenv("SECREAT_KEY")


@app.post("/register")
def post_register(user:RegisterModel,db : Session = Depends(get_db)):
    existing_user = db.query(UserDB).filter(UserDB.username == user.username).first()
    if existing_user:
        raise HTTPException(detail="User already exists ..!!",status_code=404)
    new_user = UserDB(
        first_name = user.first_name,
        last_name = user.last_name,
        username = user.username,
        password = pwt_context.hash(user.password),
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "message":"New user added Successfully",
        "id": new_user.id,
        "first_name":new_user.first_name,
        "last_name":new_user.last_name,
        "username":new_user.username,
        "created_at":new_user.created_at
    }




@app.get("/users")
def get_users(admin : HTTPAuthorizationCredentials = Depends(authenticate_admin),db:Session = Depends(get_db)):
    return db.query(UserDB).all()

@app.post("/login")
def post_login(user : LoginModel,db : Session = Depends(get_db)):
    data = db.query(UserDB).filter(UserDB.username == user.username).first()
    if not data:
        raise HTTPException(detail="Cannot login as No Resgistration has been made..!!",status_code=401)
    verify_password = pwt_context.verify(user.password,data.password)
    if not verify_password:
        raise HTTPException(detail="Invalid Password",status_code=401)

    access_token = create_token(data.username,"access",timedelta(minutes=15))
    refresh_token = create_token(data.username,"refresh",timedelta(days=7))

    db.add(RefreshTokenDB(
        refresh = refresh_token,
        user_id = data.id
    ))
    db.commit()

    return {
        "message":"Success",
        "access":access_token,"refresh":refresh_token,"token_type":"bearer"
    }

@app.post("/refresh")
def post_refresh(refresh:RefreshTokenModel,db:Session = Depends(get_db)):
    try:
        payload = jwt.decode(refresh.refresh_token,SECREAT_KEY,algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(detail="Refresh endpoint problem",status_code=500)
    stored_token = db.query(RefreshTokenDB).filter(RefreshTokenDB.refresh == refresh.refresh_token).first()

    if not stored_token or not payload.get("username"):
        raise HTTPException(detail="Stored token not found and user not found",status_code=401)

    if payload.get("type") != "refresh":
        raise HTTPException(detail="Invalid token type",status_code=401)

    db.delete(stored_token)

    new_access_token = create_token(payload.get("username"),"access",timedelta(minutes=15))
    new_refresh_token = create_token(payload.get("username"),"refresh",timedelta(days=7))

    db.add(RefreshTokenDB(
        refresh = new_refresh_token,
        user_id = stored_token.user_id
    ))
    db.commit()

    return {
        "message":"Refresh Endpoint works successfully...!!",
        "access":new_access_token,
        "refresh":new_refresh_token,
        "token_type":"bearer"
    }



def form_data(state:dict):
    """
    Turns the Graph into frontends need in a way to show a Response with a proper UI

    """

    if "__interrupt__" in state:
        info = state["__interrupt__"][0].value
        return{
            "status":InterivewStatus.IN_PROGESS,
            "question_number":info["question_number"],
            "question":info["question"],
            "attempt":info["attempt"],
            "hint":info["hint"],
            "last_verdict":state.get("verdict"),
            "last_feedback":state.get("feedback")

        }
    return {
        "status":InterivewStatus.COMPLETED,
        "last_verdict":state.get("verdict"),
        "last_feedback":state.get("feedback"),
        "summary":state["summary"]
    }

@app.post("/interview/start")
def start_interview(body:StartInterviewModel,user : UserDB = Depends(authenticate_curr_user),db : Session = Depends(get_db)):
    interview = create_interview(user_id=user.id,topic=body.topic,db=db)
    config = {"configurable": {"thread_id": str(interview.id)}}

    state = interview_graph.invoke({
        "interview_id":interview.id,
        "user_id":user.id,
        "topic":body.topic,
        "total_questions":5,
        "question_number":0,
        "results":[]
    },config)

    return {"interview_id":interview.id,**form_data(state)}


@app.post("/interview/{interview_id}/answer")
def submit_answer(interview_id:int,answer:AnswerModel,user:UserDB = Depends(authenticate_curr_user),db : Session = Depends(get_db)):
    interview = (db.query(InterviewDB).filter(InterviewDB.id == interview_id,InterviewDB.user_id == user.id).first())

    if not interview:
        raise HTTPException(detail="Interview Not found",status_code=404)
    if interview.status == InterivewStatus.COMPLETED:
        raise HTTPException(detail="interview Already Completed",status_code=404)

    config = {"configurable":{"thread_id":str(interview_id)}}

    state = interview_graph.invoke(
        Command(resume=answer.answer),config)

    return {"interview_id":interview_id,**form_data(state)}


