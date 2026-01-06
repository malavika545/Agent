from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import Student

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

Base.metadata.create_all(bind=engine)

@app.get("/")
def root(db: Session = Depends(get_db)):
    return {"status": "Database connected"}


@app.post("/students")
def add_student(name: str, age: int, db: Session = Depends(get_db)):
    student = Student(name=name, age=age)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student

from typing import List

@app.get("/students/display")
def display_students(db: Session = Depends(get_db)):
    return db.query(Student).all()
