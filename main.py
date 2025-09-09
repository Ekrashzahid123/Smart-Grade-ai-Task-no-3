from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Annotated
import json

app = FastAPI()

def load_data() -> List[dict]:
    try:
        with open("student.json", "r") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            return []  
    except (FileNotFoundError, json.JSONDecodeError):
        return [] 


def save_data(students: List[dict]) -> None:
    with open('student.json', "w") as f:
        json.dump(students, f, indent=4)

class Student(BaseModel):
    id: Annotated[int, Field(gt=0, title="ID", description="ID MUST BE UNIQUE")]
    name: Annotated[str, Field(min_length=5, max_length=50, title="Name of Student")]
    age: Annotated[int, Field(gt=5, lt=100, title="Age")]
    roll_number: Annotated[str, Field(title="Student Roll No")]
    grade: Optional[str] = None

    @field_validator("id")
    @classmethod
    def validate_unique_id(cls, value):
        students = load_data()
        if any(s["id"] == value for s in students):
            raise ValueError("Student with this ID already exists")
        return value

    @field_validator("roll_number")
    @classmethod
    def validate_unique_roll(cls, value):
        students = load_data()
        if any(s["roll_number"] == value for s in students):
            raise ValueError("Student with this roll number already exists")
        return value


@app.post("/students", response_model=Student)
def add_student(student: Student):
    students = load_data()
    students.append(student.model_dump())  
    save_data(students)
    return student

@app.get("/students_view")
def get_students():
    students = load_data()
    if not students:
        raise HTTPException(status_code=404,detail="Student not Found")
    return students   

@app.get("/students_view/{student_id}")
def get_student(id: int):
    students = load_data()
    for stud in students:
        if stud["id"] == id:
            return stud
    raise HTTPException(status_code=404, detail="Student not found")
