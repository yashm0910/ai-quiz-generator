from database import engine
from models import Base
from fastapi import FastAPI
from database import SessionLocal
from models import Question
from logics.workflow_logic import generate_quiz_from_pdf
from fastapi import UploadFile, File
from schemas import QuizRequest,AnswerInput
import shutil
import os

app = FastAPI()
Base.metadata.create_all(bind=engine)

UPLOAD_DIR = "uploaded_pdfs"

os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.post("/ingest")
async def ingest_pdf(file: UploadFile = File(...)):

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "PDF uploaded successfully",
        "pdf_path": file_path
    }
    
@app.post("/generate-quiz")
def generate_quiz(data: QuizRequest):

    questions = generate_quiz_from_pdf(
        data.pdf_path,
        data.topic
    )

    db = SessionLocal()

    for q in questions:

        row = Question(
            topic=data.topic,
            question=q["question"],
            type=q["type"],
            options=q["options"],
            answer=q["answer"],
            difficulty=q["difficulty"],
            source_pdf=data.pdf_path
        )

        db.add(row)

    db.commit()
    db.close()

    return {
        "message": "Quiz generated and stored",
        "count": len(questions)
    }
    
@app.get("/quiz")
def get_quiz(topic: str):

    db = SessionLocal()

    rows = db.query(Question).filter(
        Question.topic == topic
    ).all()

    result = []

    for r in rows:
        result.append({
            "id": r.id,
            "question": r.question,
            "type": r.type,
            "options": r.options,
            "difficulty": r.difficulty
        })

    db.close()

    return result

@app.post("/submit-answer")
def submit_answer(data: AnswerInput):

    db = SessionLocal()

    q = db.query(Question).filter(
        Question.id == data.question_id
    ).first()

    if not q:
        db.close()
        return {"error": "Question not found"}

    correct = q.answer.strip().lower() == data.user_answer.strip().lower()

    db.close()

    return {
        "question_id": q.id,
        "correct": correct,
        "correct_answer": q.answer
    }