from dotenv import load_dotenv
load_dotenv(override=True)
from sqlalchemy import String,Integer,Column,ForeignKey,DateTime,create_engine,func,Boolean,Text,UniqueConstraint
from sqlalchemy.orm import Session,declarative_base,sessionmaker,relationship
from datetime import datetime
import os
from enum import Enum
from sqlalchemy import Enum as SAEnum

database_url = os.getenv("DATABASE_URL")

engine = create_engine(
    database_url
)

SessionLocal = sessionmaker(bind=engine,autoflush=False,autocommit=False)

Base = declarative_base()

class VerdictStatus(str,Enum):
    CORRECT = "correct"
    PARTIAL_CORRECT = "partial_correct"
    INCORRECT = "incorrect"


class InterivewStatus(str,Enum):
    IN_PROGESS = "in_progess"
    COMPLETED = "completed"

TOTAL_QUESTION = 5
MAX_ATTEMPT = 2

class UserDB(Base):
    __tablename__ = "users_table"
    id = Column(Integer,primary_key=True,nullable=False,autoincrement=True)
    first_name = Column(String(255),nullable=False)
    last_name = Column(String(255),nullable=False)
    username = Column(String(255),nullable=False,unique=True)
    password = Column(String(255),nullable=False)
    is_admin = Column(Boolean,default=False)

    created_at = Column(DateTime,server_default=func.now())
    updated_at = Column(DateTime,server_default=func.now(),onupdate=func.now())

    refresh_tokens = relationship("RefreshTokenDB",back_populates="users",cascade="all,delete-orphan")
    interviews = relationship("InterviewDB",back_populates="users")


class RefreshTokenDB(Base):
    __tablename__ = "refresh_token_table"
    id = Column(Integer,primary_key=True,nullable=False,autoincrement=True)
    refresh = Column(String(512),nullable=False,unique=True)
    user_id = Column(Integer,ForeignKey("users_table.id",ondelete="CASCADE"),nullable=False)
    created_at = Column(DateTime,server_default=func.now())
    users = relationship("UserDB",back_populates="refresh_tokens")


class InterviewDB(Base):
    __tablename__ = "interview_table"
    id = Column(Integer,primary_key=True,autoincrement=True,nullable=False)
    user_id = Column(Integer,ForeignKey("users_table.id",ondelete="CASCADE"),nullable=False)
    topic = Column(Text,nullable=False)
    total_question = Column(Integer,default=TOTAL_QUESTION,nullable=False)
    current_question_no = Column(Integer,default=1,nullable=False)
    status = Column(SAEnum(InterivewStatus),default=InterivewStatus.IN_PROGESS)
    overall_feedback = Column(Text)

    completed_at = Column(DateTime)
    users = relationship("UserDB",back_populates="interviews")
    questions = relationship("QuestionDB",back_populates="interviews")


class QuestionDB(Base):
    __tablename__ = "questions_table"
    id = Column(Integer,primary_key=True,autoincrement=True,nullable=False)
    question = Column(Text,nullable=False)
    
    question_number = Column(Integer,nullable=False)
    attempt_used = Column(Integer,default=0,nullable=False)
    created_at = Column(DateTime,default=func.now())
    hint = Column(Text)
    final_verdict = Column(SAEnum(VerdictStatus))
    interview_id = Column(Integer,ForeignKey("interview_table.id",ondelete="CASCADE"),nullable=False)

    interviews = relationship("InterviewDB",back_populates="questions")
    answers = relationship("AnswerDB",back_populates="questions")
    __table_args__ = (UniqueConstraint("interview_id","question_number"),)

class AnswerDB(Base):
    __tablename__ = "answers_table"
    id = Column(Integer,primary_key=True,autoincrement=True,nullable=False)
    answer_by_user = Column(Text,nullable=False)
    no_of_attempts = Column(Integer,nullable=False)
    feedback_answers = Column(Text)
    verdict = Column(SAEnum(VerdictStatus),nullable=False)


    question_id = Column(Integer,ForeignKey("questions_table.id",ondelete="CASCADE"))
    questions = relationship("QuestionDB",back_populates="answers")
    __table_args__ = (UniqueConstraint("question_id","no_of_attempts"),)
    


Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
