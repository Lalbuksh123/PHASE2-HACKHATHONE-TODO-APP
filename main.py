from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select, SQLModel, Field
from typing import Optional, List

# Aapki database.py se imports
from database import engine, get_session, create_db_and_tables

# --- 1. Model Definition (Hamesha pehle aani chahiye) ---
class Todo(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    is_completed: bool = False
    user_id: str 

app = FastAPI()

# --- 2. CORS Setup ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

# --- 3. Endpoints ---

# Naya task create karna (Updated Fixed Version)
@app.post("/api/{user_id}/tasks", response_model=Todo)
def create_todo(user_id: str, todo: Todo, session: Session = Depends(get_session)):
    try:
        # Frontend se aaya hua data aur user_id ko mila kar naya object banana
        new_todo = Todo(
            title=todo.title, 
            is_completed=todo.is_completed, 
            user_id=user_id
        )
        session.add(new_todo)
        session.commit()
        session.refresh(new_todo)
        return new_todo
    except Exception as e:
        session.rollback()
        print(f"Database Error: {e}")
        raise HTTPException(status_code=500, detail="Database insertion failed")

# Tasks read karna
@app.get("/api/{user_id}/tasks", response_model=List[Todo])
def read_todos(user_id: str, session: Session = Depends(get_session)):
    statement = select(Todo).where(Todo.user_id == user_id)
    todos = session.exec(statement).all()
    return todos

# Task delete karna
@app.delete("/api/{user_id}/tasks/{task_id}")
def delete_task(user_id: str, task_id: int, session: Session = Depends(get_session)):
    todo = session.get(Todo, task_id)
    if not todo or todo.user_id != user_id:
        raise HTTPException(status_code=404, detail="Task not found")
    session.delete(todo)
    session.commit()
    return {"status": "success"}