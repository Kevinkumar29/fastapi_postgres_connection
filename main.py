from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Annotated
import models
from database import engine, SessionLocal
from sqlalchemy.orm import Session

app = FastAPI()

models.Base.metadata.create_all(bind = engine)

class ChoiceBase(BaseModel):
    choice_selected : str
    is_correct : bool

class QuestionBase(BaseModel):
    question_text : str
    choice_list: List[ChoiceBase]

def get_db():
    db = SessionLocal()
    try:
        yield db

    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@app.get('/')
def info():
    return {"data" : "Not Found"}

@app.get('/questions/{question_id}')
async def get_question(question_id : int, db : db_dependency):
    provide = db.query(models.Questions).filter(models.Questions.id == question_id).all()
    if not provide:
        raise HTTPException(status_code = 404, detail = "Question Not found")
    return provide

@app.get('/choices/{question_id}')
async def get_choice(question_id : int, db : db_dependency):
    provide = db.query(models.Choices).filter(models.Choices.question_id == question_id).all()
    if not provide:
        raise HTTPException(status_code = 404, detail = "No choice found for the given question id")
    return provide

@app.post("/create_question/")
async def create_question(question : QuestionBase, db : db_dependency):
    db_question = models.Questions(question_text = question.question_text)
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    for choice in question.choice_list:
        db_choice = models.Choices(choice_selected = choice.choice_selected, is_correct = choice.is_correct, question_id = db_question.id)
        db.add(db_choice)
    db.commit()
    db.refresh(db_choice)
