from dotenv import load_dotenv
load_dotenv(override=True)
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from database.schemas import *

GEMINI_MODEL = os.getenv("GEMINI_MODEL")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY is not set in .env")


if not GEMINI_MODEL:
    raise ValueError("Cannot load gimini Model and its API key !... please check this first")

QUESTION_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are a technical interviewer. Ask ONE clear, concise question on {topic}. "
               "Make difficulty rise with the question number. Return only the question text."),
    ("human", "This is question {question_number} of {total}. "
              "Do not repeat these earlier questions:\n{previous}"),
])

EVALUATE_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You grade answers in a technical interview.\n"
               "correct = accurate and covers the key points\n"
               "partial_correct = right idea but missing or vague on key points\n"
               "incorrect = wrong, off-topic, or empty\n"
               "Judge the ideas, not the wording or grammar."),
    ("human", "Question: {question}\nStudent's answer: {answer}"),
])

HINT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "The student answered an interview question poorly. Give ONE short hint "
               "(1-2 sentences) pointing toward what they missed. Never reveal the answer."),
    ("human", "Question: {question}\nStudent's answer: {answer}"),
])

SUMMARY_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are summarising a mock technical interview for a student. "
               "Be encouraging but honest, and base everything on the results given."),
    ("human", "Topic: {topic}\n\nResults:\n{results}"),
])

def make_llms(temperature: float):
    return ChatGoogleGenerativeAI(
        temperature=temperature,
        model=GEMINI_MODEL,
        google_api_key=GOOGLE_API_KEY,
        max_retries = 2,
        timeout = 60
    )

moderate_llm = make_llms(0.7)
strict_llm = make_llms(0)


question_chain = QUESTION_PROMPT | moderate_llm | StrOutputParser()
hint_chain = HINT_PROMPT | moderate_llm | StrOutputParser()

evaluate_chain = EVALUATE_PROMPT | strict_llm.with_structured_output(EvaluationModel)
summary_chain = SUMMARY_PROMPT | strict_llm.with_structured_output(InterviewSummary)