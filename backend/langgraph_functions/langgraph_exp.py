from langgraph.graph import StateGraph,START,END
from enum import Enum
from typing import TypedDict,Optional,Annotated
from database.database import *
import operator
from fastapi import HTTPException,Depends
from sqlalchemy.orm import Session
from auth.auth import *
from langgraph_functions.tools import *
from langgraph.types import interrupt
from langgraph.checkpoint.memory import MemorySaver



class Node(str,Enum):
    ASK = "ask"
    EVALUATE = "evaluate"
    HINT = "hint"
    RECORD = "record"
    SUMMARY = "summary"
    ANSWER = "answer"


class QuestionAnswerResult(TypedDict):
    question : str
    answer : str
    feedback: str
    verdict : str
    attempts : int


class MockInterview(TypedDict):
    interview_id: int
    user_id: int
    topic: str
    total_questions: int
    question_number: int            
    current_question: str
    current_question_id: int
    user_answer: str
    attempts: int                   
    verdict: Optional[VerdictStatus]
    feedback: str
    hint: str
    results: Annotated[list[QuestionAnswerResult], operator.add]   # appended once per finished question
    summary: dict





def create_interview(user_id : int,topic : str , db : Session):
    try:
        interview = InterviewDB(user_id = user_id,topic=topic)
        db.add(interview)
        db.commit()
        db.refresh(interview)
        return interview
    except:
        raise HTTPException(detail="Error while Creating a new Interview..!!",status_code=500)
    
def get_interview(interview_id : int , db: Session):
    return  db.query(InterviewDB).filter(InterviewDB.id == interview_id).first()

def save_questions(question : str,question_number:int,interview_id: int,db: Session):
    try:
        quest = QuestionDB(interview_id = interview_id,question_number = question_number,question = question)

        db.add(quest)
        db.commit()
        db.refresh(quest)
        return quest
    except:
        raise HTTPException(detail="Error while saving questions..!!",status_code=500)


def get_previous_questions(interview_id : int,db:Session):
    data = db.query(QuestionDB).filter(QuestionDB.interview_id == interview_id).all()
    return [i.question for i in data]


def save_answers(question_id : int,answer : str,feedback : str,verdict : VerdictStatus ,db: Session):
    try:
        q = db.get(QuestionDB, question_id)
        if q is None:
            raise ValueError("No Question Found")
        if q.attempt_used >= MAX_ATTEMPT:
            raise ValueError("Sorry ! All Attemps are Over")
        q.attempt_used += 1
        q.final_verdict = VerdictStatus(verdict)
        ans = AnswerDB(
            answer_by_user = answer,
            question_id = question_id,
            no_of_attempts = q.attempt_used,
            verdict = VerdictStatus(verdict),
            feedback_answers = feedback

        )
        db.add(ans)

        db.commit()
        db.refresh(ans)
        return ans
    except:
        raise HTTPException(detail="Error while saving answers",status_code=500)


def save_hints(hint : str,question_id:int,db: Session):
    try:
        q = db.get(QuestionDB,question_id)
        q.hint = hint
        db.commit()
    except:
        raise HTTPException(detail="Error while saving Hint..!!",status_code=500)

# def advance_question(interview_id : int, db:Session):
#     try:
#         interview = db.get(InterviewDB,interview_id)
#         interview.current_question_no += 1
#         db.commit()
#     except:
#         raise HTTPException(detail="Error while advance_question",status_code=500)

def get_summary_count(interview_id:int,db:Session):
    try:
        data = db.query(QuestionDB).filter(QuestionDB.interview_id == interview_id).all()

        counts = {i.value : 0 for i in VerdictStatus}
        for i in data:
            if i.final_verdict:
                counts[i.final_verdict.value] += 1
        return counts
    except:
        raise HTTPException(detail="Error while loading get_summary_count",status_code=500)

def complete_interview(interview_id:int,overall_feedback:str,db:Session):
    try:
        inter = db.get(InterviewDB,interview_id)
        inter.status = InterivewStatus.COMPLETED
        inter.overall_feedback = overall_feedback
        inter.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(inter)
        return inter
    except:
        raise HTTPException(detail="Error in Complete_interivew",status_code=500)

# ----------------------------
# Create Nodes
# ----------------------------

def ask_nodes(state:MockInterview):
    number = state["question_number"] +  1
    with SessionLocal() as db:
        previous = get_previous_questions(db=db,interview_id=state["interview_id"])
        text = get_questions.invoke({
            "topic":state["topic"],
            "question_number":number,
            "total":state["total_questions"],
            "previous":previous
        })

        q = save_questions(question=text,question_number=number,interview_id=state["interview_id"],db=db)

    return {
        "question_number":number,
        "interview_id":state["interview_id"],
        "current_question_id" :q.id,
        "current_question":text,
        "hint":"",
        "attempts": 0
    }


def evaluate_node(state:MockInterview):
    result = evalutate_answers.invoke({
        "question":state["current_question"],
        "answer" :state["user_answer"]

    })

    with SessionLocal() as db:
        save_answers(
            db=db,
            question_id=state["current_question_id"],
            answer=state["user_answer"],
            feedback=result["feedback"],
            verdict =result["verdict"]
        )
    return {
        "verdict":result["verdict"],
        "feedback":result["feedback"],
        "attempts":state["attempts"] + 1
    }

def hint_node(state:MockInterview):
    h = get_hint.invoke({
        "question":state["current_question"],
        "answer":state["user_answer"]
    })

    with SessionLocal() as db:
        save_hints(hint=h,question_id=state["current_question_id"],db=db)
    return {
        "hint":h
    }


def record_node(state:MockInterview):
    return {
        "results" :[{
            "question":state["current_question"],
            "answer":state["user_answer"],
            "hint":state["hint"],
            "feedback":state["feedback"],
            "verdict":state["verdict"],
            "interview_id":state["interview_id"],
            "attempts":state["attempts"],
        }]
    }

def summary_node(state:MockInterview):
    counts = {c.value : 0 for c in VerdictStatus}

    for r in state["results"]:
        counts[r["verdict"]] += 1

    text = "\n".join(
        f"Question : {i} \n Answer : {r["answer"]} \n Verdict : {r["verdict"]}\n NUmber of Attemps : {r["attempts"]}" for i , r in enumerate(state["results"],1)
    )

    s = summary_chain.invoke({
        "topic":state["topic"],
        "results":text
    })

    with SessionLocal() as db:
        complete_interview(interview_id=state["interview_id"],overall_feedback=s.overall_feedback,db=db)

    return {"summary": {**counts,**s.model_dump()}}

def answer_node(state:MockInterview):
    answer = interrupt({
        "question_number": state["question_number"],
        "question": state["current_question"],
        "attempt": state["attempts"] + 1,
        "hint": state.get("hint", ""),
    })
    return {"user_answer": answer}


# ----------------------------
# Adding Conditional Edges 
# ----------------------------

def route_after_evaluation(state:MockInterview):
    if state["verdict"] == VerdictStatus.CORRECT:
        return Node.RECORD
    if state["attempts"] < MAX_ATTEMPT:
        return Node.HINT

    return Node.RECORD


def route_after_record(state:MockInterview):
    if state["question_number"] < state["total_questions"]:
        return Node.ASK
    return Node.SUMMARY


builder = StateGraph(MockInterview)


builder.add_node(Node.ASK,ask_nodes)
builder.add_node(Node.ANSWER,answer_node)
builder.add_node(Node.SUMMARY,summary_node)
builder.add_node(Node.RECORD,record_node)
builder.add_node(Node.HINT,hint_node)
builder.add_node(Node.EVALUATE,evaluate_node)


builder.add_edge(START,Node.ASK)
builder.add_edge(Node.ASK,Node.ANSWER)
builder.add_edge(Node.ANSWER,Node.EVALUATE)

builder.add_conditional_edges(Node.EVALUATE,route_after_evaluation,{Node.RECORD:Node.RECORD,Node.HINT:Node.HINT})

builder.add_conditional_edges(Node.RECORD,route_after_record,{Node.ASK:Node.ASK,Node.SUMMARY:Node.SUMMARY})


builder.add_edge(Node.HINT,Node.ANSWER)

builder.add_edge(Node.SUMMARY,END)




interview_graph = builder.compile(checkpointer=MemorySaver())








