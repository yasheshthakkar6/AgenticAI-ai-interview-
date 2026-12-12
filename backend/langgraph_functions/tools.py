from langchain_core.tools import tool
from database.schemas import *
from llms.llm import *


@tool
def get_questions(topic:str,question_number : int,total:int,previous : list[str]):
    """Generate the next technical interview question on the topic."""
    return question_chain.invoke({
        "topic":topic,
        "total":total,
        "question_number":question_number,
        "previous":"\n".join(previous) or "None"
    }).strip()

@tool
def evalutate_answers(question : str,answer : str):
    """Evaluate a student's answer as correct, partial_correct or incorrect, with feedback."""
    result = evaluate_chain.invoke({
        "question":question,
        "answer":answer
    })
    return result.model_dump(mode="json")


@tool
def get_hint(question:str,answer:str):
    """Give a short hint without revealing the answer."""
    return hint_chain.invoke({
        "question":question,
        "answer":answer
    }).strip()