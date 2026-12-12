from pydantic import BaseModel,model_validator,Field
from database.database import *


class RegisterModel(BaseModel):
    first_name : str = Field(min_length=1)
    last_name : str = Field(min_length=1)
    username :str= Field(min_length=3)
    password : str= Field(min_length=3)
    password1 : str= Field(min_length=3)
    
    @model_validator(mode='after')
    def check_password(self):
        if self.password != self.password1:
            raise ValueError("Password does Not match..!")
        return self


class LoginModel(BaseModel):
    username : str
    password : str

class RefreshTokenModel(BaseModel):
    refresh_token :str

class EvaluationModel(BaseModel):
    verdict : VerdictStatus
    feedback : str = Field(description="2-3 sentences: what was right, what was missing")


class InterviewSummary(BaseModel):
    overall_feedback: str = Field(description="3-4 sentences of honest overall feedback")
    areas_for_improvement: list[str] = Field(description="3 specific things to study")

class StartInterviewModel(BaseModel):
    topic : str = Field(min_length=2)

class AnswerModel(BaseModel):
    answer : str = Field(min_length=1)
        