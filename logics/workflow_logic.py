from langgraph.graph import StateGraph,START,END
from langchain_groq import ChatGroq
from typing import TypedDict,Literal,List,Optional
from dotenv import load_dotenv
from pydantic import BaseModel,Field

import sys
import os

# Get the parent directory (one level up from notebook_experiments)
parent_dir = os.path.dirname(os.getcwd())
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from logics.context_logic import get_context

load_dotenv()

model= ChatGroq(
    model="openai/gpt-oss-20b", 
    api_key=os.getenv("api_key"),
)

class QuizQuestion(BaseModel):

    question: str
    type: str          # MCQ | TRUE_FALSE | FILL_BLANK
    options: Optional[List[str]] = None
    answer: str
    difficulty: str

class QuizOutput(BaseModel):
    questions: List[QuizQuestion]

structured_model=model.with_structured_output(QuizOutput,method="json_mode")

class PipelineState(BaseModel):

    pdf_path: Optional[str] = None
    
    topic: Optional[str] = None

    context: Optional[str] = None

    questions: Optional[List["QuizQuestion"]] = None

def context_node(state:PipelineState):
    context=get_context(
        state.pdf_path,state.topic
    )
    return {
        "context":context
    }

def question_generation(state:PipelineState):
    prompt = f"""
    Generate quiz questions from the context below.

    Topic: {state.topic}

    Context:
    {state.context}

    Requirements:
    - Create 4-5 questions of any type like MCQ, True/False, and Fill-in-the-blank questions.
    - Difficulty should be easy, medium, or hard.
    - MCQ must contain 4 options.
    - keep the level of questions similar to ones in context and strictly similar to the topic.
    
    Return the result as valid JSON following the schema.
    """
    
    response = structured_model.invoke(prompt)

    return {
        "questions": response.questions
    }

graph=StateGraph(PipelineState)

graph.add_node("context_node",context_node)
graph.add_node("question_generation",question_generation)

graph.add_edge(START,"context_node")
graph.add_edge("context_node","question_generation")
graph.add_edge("question_generation",END)

workflow=graph.compile()

workflow

def generate_quiz_from_pdf(pdf_path: str, topic: str):

    initial_state = PipelineState(
        pdf_path=pdf_path,
        topic=topic
    )

    result = workflow.invoke(initial_state)

    questions = [q.model_dump() for q in result["questions"]]

    return questions
