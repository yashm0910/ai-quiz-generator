from pydantic import BaseModel


class QuizRequest(BaseModel):
    pdf_path: str
    topic: str
    
class AnswerInput(BaseModel):
    question_id: int
    user_answer: str